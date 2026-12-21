# CropWise · Crop Recommendation System

[**Open the live application**](https://cropwise-application.netlify.app/) · [Model and evaluation](#model-and-evaluation) · [Run locally](#run-locally)

CropWise ranks crops from seven readings — nitrogen, phosphorus, potassium, soil pH, temperature, humidity and rainfall. It explains the strongest match and shows up to two alternatives with nonzero scores.

![Rice fields](web/static/field.webp)

## Try it

1. Select **Use sample data**, then **Get recommendation**. The sample ranks rice first.
2. Expand the SHAP explanation to see how each reading affects the model score. Try a different rainfall value and compare.
3. Open **Performance** to inspect the confusion matrix and per-crop metrics.

The interface supports English, हिन्दी, తెలుగు, اردو and தமிழ், including right-to-left Urdu. It includes a light and dark theme, illustrated crop results and a searchable directory. The model predicts 22 crops. The other 11 directory entries are marked as reference only.

## Model and evaluation

The scikit-learn pipeline fits a MinMaxScaler on the training rows and applies a 100-tree Random Forest. It uses the existing 2,200-row [crop dataset](Crop_recommendation.csv) with an 80/20 split and random seed 42.

| Holdout metric | Result |
|---|---:|
| Correct predictions | 437 / 440 |
| Accuracy | 99.32% |
| Macro precision | 99.26% |
| Macro recall | 99.33% |
| Macro F1 | 99.26% |

These results describe one test split. Model scores do not predict the probability of a successful harvest. Interventional SHAP compares all 128 subsets of the seven inputs against 64 fixed training samples. Contributions explain changes from the reference score in percentage points.

**Weather and privacy.** With permission, the browser sends approximate coordinates rounded to two decimal places to [Open-Meteo](https://open-meteo.com/) for current temperature, humidity and rain plus showers over the previous 30 complete days. The dataset does not specify a rainfall period or nutrient units. Check the readings and local conditions before using the results. The hosted edition processes predictions in the browser. Theme and language preferences stay in local storage.

## Run locally

Clone the project and enter the directory.

```sh
git clone https://github.com/rahulsingh-csit/Crop-Recommendation-System.git
cd Crop-Recommendation-System
```

### Python application

In Windows PowerShell with Python 3.11 or 3.12 installed, run the following commands.

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe app.py
```

Open [localhost on port 5000](http://127.0.0.1:5000). On macOS or Linux, create the environment with `python3 -m venv venv` and use `venv/bin/python` as the interpreter. The Flask app uses Waitress and fits the pipeline once per process. No pickle files are needed.

### Browser application

Run `python -m http.server 8000 --directory web` from the repository root and open [localhost on port 8000](http://localhost:8000). The exported model runs entirely in JavaScript. Both versions share the illustrations under `web/static/`.

## Test and rebuild

Run these commands with the virtual environment active.

```sh
python -m unittest -v
python benchmark.py
python export_site.py
```

The benchmark starts a temporary local server. The export script regenerates `web/index.html` and `web/model.js` from the Flask template and trained pipeline. Check the resulting browser app after changing the template or model. Commit the regenerated files with the source changes. The original notebook remains available for exploration. The application trains from the CSV independently.

## Deployment

The current Netlify deployment uses the static contents of `web/`. The included `netlify.toml` sets that publish directory for a repository-based deployment. A manual deployment does not automatically track future GitHub commits. Use HTTPS for browser geolocation.
