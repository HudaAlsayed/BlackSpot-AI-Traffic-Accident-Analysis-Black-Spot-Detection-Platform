# ML Pipeline — Run Order Guide

These scripts prepare your data and train the model.
Run them **once**, in this exact order, before starting the web app.

---

## Prerequisites

```bash
pip install pandas scikit-learn xgboost imbalanced-learn shap folium joblib matplotlib
```

You also need the raw dataset file:
```
data/US_Accidents_March23.csv
```
Place it in the `data/` folder (create it if it doesn't exist).

---

## Step-by-Step Execution

### Step 1 — Filter by State
```bash
python ml_pipeline/filter_states.py
```
- **Input:** `data/US_Accidents_March23.csv`
- **Output:** `data/filtered_states.csv`
- Keeps only CA, TX, NY to reduce dataset size

---

### Step 2 — Verify the filtered data (optional)
```bash
python ml_pipeline/check_filtered.py
```
- **Input:** `data/filtered_states.csv`
- Prints shape and state counts — just a sanity check

---

### Step 3 — Clean & engineer features
```bash
python ml_pipeline/clean_data.py
```
- **Input:** `data/filtered_states.csv`
- **Output:** `data/cleaned_data.csv`
- Adds: Hour, Month, DayOfWeek, Is_Night, Bad_Weather, Rush_Hour, Weekend, Road_Complexity, Weather_Severity, Blackspot_Area, Risk_Score

---

### Step 4 — Prepare DBSCAN sample
```bash
python ml_pipeline/prepare_dbscan.py
```
- **Input:** `data/cleaned_data.csv`
- **Output:** `data/dbscan_sample.csv`
- Takes a 10,000-row sample for clustering performance

---

### Step 5 — Run DBSCAN clustering
```bash
python ml_pipeline/run_dbscan.py
```
- **Input:** `data/dbscan_sample.csv`
- **Output:** `data/dbscan_results.csv`
- Identifies accident blackspot clusters using density-based clustering

---

### Step 6 — Generate blackspot map
```bash
python ml_pipeline/visualize_blackspots.py
```
- **Input:** `data/dbscan_results.csv`
- **Output:** `data/blackspots_map.html`
- Interactive Folium map of all blackspot clusters

---

### Step 7 — Train XGBoost model  ⭐ (this is the one Flask uses)
```bash
python ml_pipeline/train_xgboost_model.py
```
- **Input:** `data/cleaned_data.csv`
- **Output:** `data/xgboost_model.pkl`, `data/xgboost_feature_importance.csv`
- Trains multi-class classifier (Low / Medium / High Risk) with SMOTE balancing

---

### Step 8 — (Optional) Train Random Forest baseline
```bash
python ml_pipeline/train_prediction_model.py
```
- **Input:** `data/cleaned_data.csv`
- **Output:** `data/feature_importance.csv`
- Binary classifier (Low/Medium vs High) — for comparison only

---

### Step 9 — (Optional) SHAP explainability
```bash
python ml_pipeline/shap_explain_model.py
```
- **Input:** `data/xgboost_model.pkl`, `data/cleaned_data.csv`
- **Output:** `data/shap_global_summary.png`, `data/shap_*.png`
- Visual feature importance using SHAP values

---

### Step 10 — Test explainability module
```bash
python ml_pipeline/test_explainability.py
```
- Tests `explain_prediction.py` with a sample input
- No files needed — quick unit test

---

## After running the pipeline

The web app needs exactly this file:
```
data/xgboost_model.pkl     ← produced by Step 7
```

Then start the web app:
```bash
python app.py
```

To show the full blackspot map inside the web app, place this in `app.py`:
```python
from flask import send_file

@app.route("/blackspots-full-map")
def blackspots_full_map():
    return send_file("data/blackspots_map.html")
```

---

## Data flow summary

```
US_Accidents_March23.csv
        ↓ filter_states.py
filtered_states.csv
        ↓ clean_data.py
cleaned_data.csv
        ↓                    ↓
prepare_dbscan.py     train_xgboost_model.py
        ↓                    ↓
dbscan_sample.csv     xgboost_model.pkl  ← Flask loads this
        ↓
run_dbscan.py
        ↓
dbscan_results.csv
        ↓
visualize_blackspots.py
        ↓
blackspots_map.html  ← embedded in web app
```
