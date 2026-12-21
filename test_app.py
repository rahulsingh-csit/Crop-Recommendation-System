"""Run with python -m unittest -v from the project folder."""
import unittest
import numpy as np
import pandas as pd
from app import app, model, FEATURES, explain, dashboard, ART


class CropTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_dashboard(self):
        r = self.client.get('/')
        self.assertEqual(r.status_code,200)
        self.assertIn(b'Confusion matrix',r.data)
        self.assertEqual(np.sum(dashboard['rows']),dashboard['test'])
        self.assertEqual(np.trace(dashboard['rows']),dashboard['correct'])

    def test_samples_and_shap(self):
        data = pd.read_csv('Crop_recommendation.csv').drop_duplicates('label')
        self.assertEqual(set(data.label),set(ART))
        fields = ['Nitrogen','Phosporus','Potassium','Temperature','Humidity','Ph','Rainfall']
        for _,row in data.iterrows():
            with self.subTest(crop=row.label):
                values = row[FEATURES].to_numpy(dtype=float)
                probs = model.predict_proba(pd.DataFrame([values],columns=FEATURES))[0]
                idx = int(np.argmax(probs))
                self.assertEqual(model.classes_[idx],row.label)
                base, contributions = explain(values,idx)
                self.assertAlmostEqual(base+sum(x for _,x in contributions),100*probs[idx])
                r = self.client.post('/predict',data=dict(zip(fields,values)))
                self.assertEqual(r.status_code,200)
                import re
                urls = re.findall(r'<img class="plant" src="([^"]+)"',r.text)
                expected = ['/static/crops/'+model.classes_[i]+'.webp'
                            for i in np.argsort(-probs,kind='stable')[:3] if probs[i]>0]
                self.assertEqual(urls,expected)
                for url in urls:
                    with self.client.get(url) as image:
                        self.assertEqual(image.status_code,200)
                        self.assertEqual(image.mimetype,'image/webp')
                        self.assertIn('max-age=86400',image.headers['Cache-Control'])
                self.assertEqual(r.data.count(b'class="match"'),min(3,np.count_nonzero(probs)))
                self.assertIn(b'SHAP explanation',r.data)

    def test_invalid(self):
        self.assertEqual(self.client.post('/predict',data={}).status_code,400)

    def test_rice(self):
        r = self.client.post('/predict',data=dict(Nitrogen=90,Phosporus=42,Potassium=43,
            Temperature=20.87,Humidity=82,Ph=6.5,Rainfall=202.93))
        self.assertIn(b'<h3>Rice</h3>',r.data)
