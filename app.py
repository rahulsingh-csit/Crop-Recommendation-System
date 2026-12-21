"""Run beside Crop_recommendation.csv and templates/index.html with python app.py."""
from pathlib import Path
from functools import lru_cache

from math import comb
from sklearn.metrics import classification_report, confusion_matrix
import numpy as np
import pandas as pd
from flask import Flask, render_template, request
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import MinMaxScaler

app = Flask(__name__, static_folder='web/static', static_url_path='/static')
app.config.update(SEND_FILE_MAX_AGE_DEFAULT=86400, MAX_CONTENT_LENGTH=16384)
FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]


def train():
    data = pd.read_csv(Path(__file__).with_name("Crop_recommendation.csv"))
    # Match the notebook's split. Keep crop names as labels.
    x_train, x_test, y_train, y_test = train_test_split(
        data[FEATURES], data["label"], test_size=0.2, random_state=42
    )
    pipeline = make_pipeline(
        MinMaxScaler(), RandomForestClassifier(n_estimators=100, random_state=42)
    )
    pipeline.fit(x_train, y_train)
    print(f"Test accuracy on {len(y_test)} rows: {pipeline.score(x_test, y_test):.2%}")
    labels = list(pipeline.classes_)
    predicted = pipeline.predict(x_test)
    matrix = confusion_matrix(y_test, predicted, labels=labels)
    report = classification_report(y_test, predicted, labels=labels, output_dict=True, zero_division=0)
    metrics = [('Accuracy', report['accuracy'])] + [
        ('Macro '+title,report['macro avg'][key])
        for title,key in [('precision','precision'),('recall','recall'),('F1','f1-score')]
    ]
    dashboard = dict(metrics=metrics, labels=[display(k) for k in labels], rows=matrix.tolist(),
                     train=len(x_train), test=len(x_test), correct=int(matrix.trace()),
                     errors=[(display(labels[i]),display(labels[j]),int(matrix[i,j]))
                             for i,j in zip(*np.nonzero(matrix)) if i != j],
                     details=[(display(k),report[k]) for k in labels])
    background = x_train.sample(n=64,random_state=42).to_numpy()
    return pipeline, dashboard, background, x_train.min().to_numpy(), x_train.max().to_numpy()


def display(key):
    names = {'chickpea':'Gram (Chickpea)', 'pigeonpeas':'Pigeon pea', 'blackgram':'Black gram',
             'mungbean':'Mung bean','kidneybeans':'Kidney beans','mothbeans':'Moth beans'}
    return names.get(key, key.capitalize())


# Known image filenames. No sprite positions are used.
ART = "rice maize jute cotton coconut papaya orange apple muskmelon watermelon grapes mango banana pomegranate lentil blackgram mungbean mothbeans pigeonpeas kidneybeans chickpea coffee".split()
NAMES = ['Nitrogen','Phosphorus','Potassium','Temperature','Humidity','Soil pH','Rainfall']


def explain(values, target):
    return _explain(tuple(map(float,values)),int(target))


@lru_cache(maxsize=256)
def _explain(values, target):
    """Exact interventional Shapley values relative to 64 fixed background rows."""
    n = len(values)
    masks = np.arange(1 << n)
    active = (masks[:,None] & (1 << np.arange(n))) != 0
    # For each subset retain the selected input features, filling the others
    # from the same reference row. Evaluate all 128 subsets in one batch.
    batch = np.where(active[:,None,:], values, background[None,:,:])
    frame = pd.DataFrame(batch.reshape(-1,n), columns=FEATURES)
    scores = model.predict_proba(frame)[:,target].reshape(len(masks),-1).mean(axis=1)
    contributions = []
    for i in range(n):
        bit = 1 << i
        effect = sum((scores[m | bit]-scores[m]) / (n*comb(n-1,m.bit_count()))
                     for m in range(1 << n) if not m & bit)
        contributions.append((NAMES[i],100*effect))
    contributions.sort(key=lambda item: -abs(item[1]))
    return 100*scores[0], contributions


# Fit once per server start. The old pickle files are not used.
model, dashboard, background, lower, upper = train()


@app.context_processor
def dashboard_data():
    return dict(stats=dashboard)


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/predict")
def predict():
    form = request.form
    try:
        # Accept the original form's spelling and the corrected spelling.
        values = np.array([
            form.get("Nitrogen"), form.get("Phosphorus", form.get("Phosporus")),
            form.get("Potassium"), form.get("Temperature"), form.get("Humidity"),
            form.get("Ph", form.get("pH")), form.get("Rainfall")
        ], dtype=float)
        if not np.isfinite(values).all():
            raise ValueError
    except (TypeError, ValueError):
        return render_template("index.html", result="Enter seven valid numbers."), 400
    if (values[[0, 1, 2, 6]] < 0).any() or not 0 <= values[4] <= 100 or not 0 <= values[5] <= 14:
        return render_template("index.html", result="Check nutrients and rainfall (nonnegative), humidity (0–100%) and pH (0–14)."), 400
    if np.abs(values).max() > 1e9:
        return render_template("index.html", result="Check the magnitude of your readings."), 400
    probs = model.predict_proba(pd.DataFrame([values], columns=FEATURES))[0]
    order = np.argsort(-probs, kind='stable')
    ranked = []
    for idx in order[:3]:
        if probs[idx] <= 0:
            break  # Zero probability crops are tied; do not invent a ranking.
        key = model.classes_[idx]

        ranked.append(dict(name=display(key), score=100*probs[idx],
                           image=str(key) if key in ART else None))
    baseline, impacts = explain(values, int(order[0]))
    outside = [name for name,lo,v,hi in zip(NAMES,lower,values,upper) if not lo <= v <= hi]
    return render_template("index.html", ranked=ranked, baseline=baseline, impacts=impacts,
                           outside=outside, result=ranked[0]['name'])


if __name__ == "__main__":
    from waitress import serve
    print("Open http://127.0.0.1:5000")
    serve(app, host="127.0.0.1", port=5000, threads=4, max_request_body_size=16384)
