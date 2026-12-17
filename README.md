# ScamShield AI

## Run locally

From this directory, install the pinned dependencies and start the app:

```shell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The app loads the included trained model and dashboard data. `model.py` and
`india_experiment.py` are only needed to retrain the model or regenerate the
evaluation CSVs; the training data is the UCI SMS Spam Collection in
`data/sms.raw`.

## Deploy on Streamlit Community Cloud

Create an app from the `mbavesh6421/ScamShield-ai` repository and choose
`app.py` as the main file when these files are at the repository root. If the
app folder is retained as a subdirectory, use `scamshield/app.py`. The model,
normalizer, and dashboard data must stay alongside `app.py` (with the training
data under `data/`).

The classifier uses de-obfuscation, word and character TF-IDF features, and
Logistic Regression.
