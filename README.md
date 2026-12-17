# CivicPulse Streamlit Dashboard

The original NYC 311 source file is approximately 11.8 GB. This application does not need that file to display project results: the executed notebook's compact statistics are embedded in `app.py`.

Do not upload the full 11.8 GB dataset to Streamlit Community Cloud. Use **Explore uploaded data** only for smaller extracts (recommended under 200 MB). Use the executed notebook and DuckDB workflow for full-scale local analysis.

## Run locally
```bash
python -m pip install -r requirements.txt
streamlit run app.py
```
Open the local URL printed by Streamlit, normally http://localhost:8501.

## Deploy
Upload `app.py`, `requirements.txt`, and `.streamlit/config.toml` to a GitHub repository, then deploy at https://share.streamlit.io/.

## Pages
Overview; Classification performance; Review capacity; Regression performance; Category analysis; Borough analysis; Operational simulation; Data drift & monitoring; Explore uploaded data; Methodology & notes.

## Prediction limitation
This build is a results dashboard and CSV exploration app. It does not claim to generate new complaint-level predictions. The final notebook's scorer requires the exact fitted models, preprocessing, cutoffs and historical queue/building state. Export and test those from the executed notebook before enabling live-style scoring. The raw dataset is not bundled.
