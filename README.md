# BlackSpot AI – Intelligent Traffic Accident Analysis & Blackspot Detection

BlackSpot AI is a web-based traffic accident analysis platform that uses artificial intelligence, machine learning, and geospatial analysis to identify accident-prone locations, assess accident risk, and provide explainable safety recommendations.

The system combines **DBSCAN clustering, XGBoost classification, SHAP explainability, and an AI recommendation pipeline** within an interactive platform designed for drivers, traffic authorities, and system administrators.

## Key Features

### AI-Powered Accident Analysis
- **Blackspot Detection:** Uses DBSCAN clustering to identify accident hotspots based on geographic accident density.
- **Accident Risk Prediction:** Applies an XGBoost classification model to categorize driving conditions into Low, Medium, and High risk levels.
- **Explainable AI (XAI):** Integrates rule-based explanations and SHAP to help users understand the factors influencing prediction results.
- **Safety Recommendations:** Generates contextual safety suggestions based on predicted risk levels and environmental conditions.
- **AI Agent Pipeline:** Connects prediction, explanation generation, and recommendation generation into one workflow.

### Interactive Mapping & Route Analysis
- Interactive maps displaying detected accident blackspots.
- Blackspot details and risk indicators.
- Location search and route planning.
- Route-risk evaluation using nearby detected blackspots.
- Navigation links through Google Maps.

### Role-Based Platform

**Drivers**
- Explore accident risk maps and detected blackspots.
- Predict accident risk based on road, weather, and time conditions.
- View explanations and safety recommendations.
- Search locations and evaluate route risk.
- Submit accident and incident reports.

**Traffic Authorities**
- Review and manage submitted incident reports.
- Verify reports and update their status.
- View accident summaries and blackspot insights.
- Access analytical dashboards.
- Export reports in CSV and PDF formats.

**System Administrators**
- View system statistics and registered driver accounts.
- Create and manage traffic authority accounts.
- Activate, deactivate, or suspend authority accounts.
- Export administrative statistics.

## AI & Machine Learning Methodology

### 1. Data Preparation
The project uses the U.S. Accidents Dataset, covering historical accident records from 2016 to 2023.

Data preparation includes:
- Filtering records from California, Texas, and New York.
- Handling missing values.
- Extracting temporal features such as hour, month, and day of the week.
- Creating engineered features related to weather, road complexity, rush hours, weekends, and nighttime conditions.

### 2. Blackspot Detection – DBSCAN
DBSCAN (Density-Based Spatial Clustering of Applications with Noise) is used to identify geographic concentrations of traffic accidents.

The clustering process uses:
- Latitude
- Longitude
- Accident severity

Feature scaling is applied using StandardScaler before clustering. The resulting clusters are used to identify and visualize accident hotspots through interactive Folium maps.

### 3. Accident Risk Prediction – XGBoost
An XGBoost classification model predicts accident risk based on environmental, temporal, infrastructure, and engineered features.

The model classifies conditions into three categories:
- Low Risk
- Medium Risk
- High Risk

Random Forest was evaluated during model selection, while XGBoost was selected for the final prediction component. SMOTE was applied to address class imbalance during model training.

### 4. Explainable AI – SHAP & Rule-Based Explanations
BlackSpot AI incorporates two complementary explanation approaches:

- **Rule-Based Explainability:** Converts relevant conditions, such as low visibility, rain, and nighttime driving, into understandable explanations.
- **SHAP (SHapley Additive exPlanations):** Analyzes feature contributions to individual predictions and overall model behavior.

SHAP outputs include global feature importance and local explanations for different predicted risk levels.

### 5. AI Recommendation Pipeline
The AI pipeline combines the main prediction components into a single workflow:

1. Receive road, weather, and environmental conditions.
2. Load the trained XGBoost model.
3. Predict the accident risk level.
4. Generate human-readable explanations.
5. Produce contextual safety recommendations.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Languages | Python, HTML, CSS, JavaScript, SQL |
| Backend | Flask, Jinja2, Werkzeug |
| Database | SQLite |
| Machine Learning | XGBoost, Scikit-learn, Imbalanced-learn |
| Explainable AI | SHAP |
| Data Processing | Pandas, NumPy |
| Geospatial Visualization | Folium, Leaflet.js |
| Visualization | Matplotlib |
| Route Services | OSRM, Google Maps links |
| Testing | Locust |

## System Architecture

BlackSpot AI integrates the web application with data-processing and AI components.

- **Frontend:** Provides role-based dashboards, interactive maps, forms, and visualizations.
- **Backend:** Flask manages application routes, authentication, database operations, and integration with AI modules.
- **Database:** SQLite stores user accounts, authority accounts, reports, blackspot records, and prediction history.
- **AI Modules:** Handle data preparation, DBSCAN clustering, XGBoost prediction, SHAP explanations, and recommendation generation.

## Dataset

The project uses the **U.S. Accidents Dataset (2016–2023)**.

For processing and analysis, the project focuses on selected states:
- California
- Texas
- New York

The original dataset and generated processing files are not included in this repository because of their size. Users must obtain the dataset separately and prepare the required data files before running the complete analytical pipeline.

## Project Structure

```text
road_safety_app/
│
├── app.py
├── ai_agent_pipeline.py
├── explain_prediction.py
├── seed_data.py
├── test_model_predection.py
├── requirements.txt
├── .gitignore
│
├── ml_pipeline/
│   ├── check_filtered.py
│   ├── clean_data.py
│   ├── filter_states.py
│   ├── prepare_dbscan.py
│   ├── run_dbscan.py
│   ├── shap_explain_model.py
│   ├── test_explainability.py
│   ├── train_prediction_model.py
│   ├── train_xgboost_model.py
│   └── visualize_blackspots.py
│
├── templates/
│
└── static/
```

*Note: Generated datasets, trained model files, and other runtime outputs are maintained separately and may need to be prepared locally.*

## Installation & Setup

### Prerequisites
- Python
- pip
- A modern web browser
- The required dataset and model/output files for the relevant application features

### 1. Clone the Repository

```bash
git clone https://github.com/HudaAlsayed/BlackSpot-AI.git
cd BlackSpot-AI/road_safety_app
```

Replace `YOUR-USERNAME` with your GitHub username.

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows**
```bash
venv\Scripts\activate
```

**Linux / macOS**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Prepare Project Data

Obtain the U.S. Accidents Dataset separately and prepare the required filtered datasets, trained model, and generated outputs according to the project's data-processing pipeline.

### 5. Run the Application

```bash
python app.py
```

The application entry point and its configuration determine the local address and port. Check the Flask startup message in your terminal for the URL.

*The complete application requires the appropriate local data and model files. The repository does not include the original large datasets.*

## Project Limitations

- Analysis is based on historical U.S. accident records rather than live traffic data.
- The dataset focuses on selected U.S. states and may not represent traffic conditions in other regions.
- Real-time traffic sensors and live traffic feeds are not integrated.
- Predictive results depend on the quality and coverage of the available historical data.

## Future Improvements

Potential extensions include:
- Integration with real-time traffic and weather APIs.
- Mobile application support and location-based alerts.
- Advanced predictive models and expanded datasets.
- Improved safer-route optimization.
- Expanded explainability and regional analysis.
- Cloud deployment and scalable data pipelines.
- Integration with smart transportation and emergency systems.

## Project Purpose

BlackSpot AI was developed as an intelligent decision-support platform to demonstrate how machine learning, geospatial clustering, and explainable AI can be combined to support traffic accident analysis and road safety.

The platform aims to make accident patterns easier to understand, highlight high-risk locations, and provide useful insights for drivers and traffic authorities.
