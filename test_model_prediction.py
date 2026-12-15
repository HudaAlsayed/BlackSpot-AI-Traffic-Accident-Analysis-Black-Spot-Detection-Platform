import joblib
import pandas as pd


model = joblib.load("data/xgboost_model.pkl")

features = [
    "Visibility(mi)",
    "Precipitation(in)",
    "Temperature(F)",
    "Humidity(%)",
    "Pressure(in)",
    "Wind_Speed(mph)",
    "Hour",
    "Month",
    "DayOfWeek",
    "Is_Night",
    "Junction",
    "Traffic_Signal",
    "Crossing",
    "Stop",
    "Distance(mi)",
    "Bad_Weather",
    "Rush_Hour",
    "Weekend",
    "Blackspot_Area",
    "Road_Complexity",
    "Weather_Severity",
]

input_data = {
    "Visibility(mi)": 10,
    "Precipitation(in)": 0,
    "Temperature(F)": 72,
    "Humidity(%)": 35,
    "Pressure(in)": 30,
    "Wind_Speed(mph)": 1,
    "Hour": 12,
    "Month": 5,
    "DayOfWeek": 2,
    "Is_Night": 0,
    "Junction": 0,
    "Traffic_Signal": 0,
    "Crossing": 0,
    "Stop": 0,
    "Distance(mi)": 0.01,
    "Bad_Weather": 0,
    "Rush_Hour": 0,
    "Weekend": 0,
    "Blackspot_Area": 0,
    "Road_Complexity": 0,
    "Weather_Severity": 0,
}

df = pd.DataFrame([input_data])[features]

prediction_number = int(model.predict(df)[0])
risk_labels = {0: "Low Risk", 1: "Medium Risk", 2: "High Risk"}
predicted_label = risk_labels[prediction_number]

print("Input dataframe:")
print(df)
print()
print("Raw prediction number:", prediction_number)
print("Predicted label:", predicted_label)

if hasattr(model, "predict_proba"):
    print("Prediction probabilities:", model.predict_proba(df)[0].tolist())
