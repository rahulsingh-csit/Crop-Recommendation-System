# CropWise · Crop Recommendation System

[**Open the live application**](https://cropwise-application.netlify.app/) · [Model and evaluation](#model-and-evaluation) · [Installation and Usage](#installation-and-usage) · [Contact](#contact)

## Description

CropWise ranks crops from seven readings — nitrogen, phosphorus, potassium, soil pH, temperature, humidity and rainfall. It explains the strongest match and shows up to two alternatives with nonzero scores.

![Rice fields](web/static/field.webp)

## Key Features

- **Ranked recommendations.** Compare up to three crops with nonzero model scores. Each result includes a crop illustration.
- **Explanations.** See which readings raised or lowered the top crop’s score against a reference sample.
- **Optional weather lookup.** Allow location access to fill temperature, humidity and rainfall, then review or edit the values before prediction.
- **Multilingual interface.** Choose English, हिन्दी, తెలుగు, اردو or தமிழ். Urdu uses a right-to-left layout. Switch between light and dark themes.
- **Crop directory.** Search 33 entries. The model can recommend 22 crops and labels the other 11 as reference only.
- **Performance dashboard.** Explore the confusion matrix and compare precision, recall and F1 across crops.

### Try it

1. Select **Use sample data**, then **Get recommendation**. The sample ranks rice first.
2. Expand the SHAP explanation to see how each reading affects the model score. Try a different rainfall value and compare.
3. Open **Performance** to inspect the confusion matrix and per-crop metrics.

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

## Technologies Used

| Area | Technology and purpose |
|---|---|
| Data and training | Python, pandas and NumPy prepare the readings. Scikit-learn scales the inputs and trains the Random Forest. |
| Explanations | Interventional SHAP measures each input’s contribution to the top score. |
| Python application | Flask renders the interface and handles predictions. Waitress serves the app. |
| Browser application | HTML, CSS and JavaScript display results and run the exported model locally in the browser. |
| Weather | The Geolocation API supplies approximate coordinates for Open-Meteo requests. |
| Hosting | Netlify serves the static files in `web/`. |

## Installation and Usage

Use the [live application](https://cropwise-application.netlify.app/) without installing anything. To run locally, choose either the Python app or the browser app after cloning.

### Clone the repository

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

### Test and rebuild

Activate the Python environment with `.\venv\Scripts\Activate.ps1` in PowerShell or `source venv/bin/activate` on macOS and Linux. Then run the tests, benchmark and export.

```sh
python -m unittest -v
python benchmark.py
python export_site.py
```

The benchmark starts a temporary local server. The export script regenerates `web/index.html` and `web/model.js` from the Flask template and trained pipeline. Check the resulting browser app after changing the template or model. Commit the regenerated files with the source changes. The original notebook remains available for exploration. The application trains from the CSV independently.

### Deployment

The current Netlify deployment uses the static contents of `web/`. The included `netlify.toml` sets that publish directory for a repository-based deployment. A manual deployment does not automatically track future GitHub commits. Use HTTPS for browser geolocation.

## Future Enhancements

- Collect and validate training data for the 11 reference-only crops before adding them to the model.
- Document nutrient units and rainfall periods so users can match field measurements to the training data.
- Evaluate the model across regions and growing seasons to see where recommendations are reliable.
- Add automated tests that compare Python and browser predictions for the same readings.

## Acknowledgements

Thanks to the contributors behind the [crop dataset](Crop_recommendation.csv), the [scikit-learn](https://scikit-learn.org/) and [Flask](https://flask.palletsprojects.com/) communities, and [Open-Meteo](https://open-meteo.com/) for weather data.

## Contact

**Rahul Singh** · [GitHub](https://github.com/rahulsingh-csit) · [LinkedIn](https://linkedin.com/in/rahul-singh-65a146196)

To report a bug or suggest a feature, [open a GitHub issue](https://github.com/rahulsingh-csit/Crop-Recommendation-System/issues).
