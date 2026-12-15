import pandas as pd
import joblib

from explain_prediction import explain_prediction, generate_recommendations

# Load trained XGBoost model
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
    "Weather_Severity"
]

risk_labels = {
    0: "Low Risk",
    1: "Medium Risk",
    2: "High Risk"
}

def predict_with_agent(input_data):

    # Automatically create engineered features

    input_data["Bad_Weather"] = int(
        input_data["Visibility(mi)"] < 2
        or input_data["Precipitation(in)"] > 0.1
    )

    input_data["Rush_Hour"] = int(
        (7 <= input_data["Hour"] <= 9)
        or (16 <= input_data["Hour"] <= 18)
    )

    input_data["Weekend"] = int(
        input_data["DayOfWeek"] >= 5
    )

    # Convert to DataFrame
    input_df = pd.DataFrame([input_data])

    # Keep correct feature order
    input_df = input_df[features]

    # Predict
    prediction = model.predict(input_df)[0]
    print("Raw prediction:", prediction)
    print("Prediction probabilities:", model.predict_proba(input_df))
    print(input_df)

    predicted_label = risk_labels[prediction]

    # Explain prediction
    explanations = explain_prediction(
        input_data,
        predicted_label
    )

    # Generate recommendations
    recommendations = generate_recommendations(
        predicted_label,
        explanations
    )

    return predicted_label, explanations, recommendations


# Test sample
sample_input = {
    "Visibility(mi)": 8,
    "Precipitation(in)": 0,
    "Temperature(F)": 72,
    "Humidity(%)": 40,
    "Pressure(in)": 30.2,
    "Wind_Speed(mph)": 5,
    "Hour": 13,
    "Month": 4,
    "DayOfWeek": 1,
    "Is_Night": 0,
    "Junction": 0,
    "Traffic_Signal": 0,
    "Crossing": 0,
    "Stop": 0,
    "Blackspot_Area": 1,
    "Road_Complexity": 3,
    "Weather_Severity": 2.1,
    "Distance(mi)": 0.2
}

prediction, explanations, recommendations = predict_with_agent(sample_input)

print("AI Agent Prediction:", prediction)

print("\nExplanations:")
for e in explanations:
    print("-", e)

print("\nRecommendations:")
for r in recommendations:
    print("-", r)