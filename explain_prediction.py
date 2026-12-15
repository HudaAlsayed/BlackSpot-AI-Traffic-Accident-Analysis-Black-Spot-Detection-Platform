import csv
import os


def load_feature_importance():
    path = os.path.join(os.path.dirname(__file__), "data", "xgboost_feature_importance.csv")
    if not os.path.exists(path):
        return {}

    importance = {}
    try:
        with open(path, newline="") as f:
            for row in csv.DictReader(f):
                importance[row["Feature"]] = float(row["Importance"])
    except Exception as e:
        print("FEATURE IMPORTANCE ERROR:", repr(e))
    return importance


def explain_prediction(input_data, predicted_label):
    explanations = []
    importance = load_feature_importance()

    def add(feature, text):
        explanations.append((importance.get(feature, 0), text))

    if input_data["Visibility(mi)"] < 2:
        add("Visibility(mi)", "Low visibility may increase accident risk.")
    elif predicted_label == "Low Risk" and input_data["Visibility(mi)"] >= 8:
        add("Visibility(mi)", "Good visibility supports a lower risk prediction.")

    if input_data["Precipitation(in)"] > 0.1:
        add("Precipitation(in)", "Rain or precipitation may make roads slippery.")
    elif predicted_label == "Low Risk" and input_data["Precipitation(in)"] == 0:
        add("Precipitation(in)", "No precipitation keeps the road condition safer.")

    if input_data["Is_Night"] == 1:
        add("Is_Night", "Night driving reduces visibility and reaction time.")
    elif predicted_label == "Low Risk" and input_data["Is_Night"] == 0:
        add("Is_Night", "Daytime driving supports a lower risk prediction.")

    if input_data.get("Road_Complexity", 0) >= 3:
        add("Road_Complexity", "Road complexity is high because multiple road features are present.")
    elif predicted_label == "Low Risk" and input_data.get("Road_Complexity", 0) == 0:
        add("Road_Complexity", "Road complexity is low with fewer conflict points.")

    if input_data.get("Bad_Weather", 0) == 1:
        add("Bad_Weather", "Bad weather conditions are present.")
    elif predicted_label == "Low Risk" and input_data.get("Bad_Weather", 0) == 0:
        add("Bad_Weather", "Weather conditions are not flagged as hazardous.")

    if input_data.get("Weather_Severity", 0) >= 1.5:
        add("Weather_Severity", "Weather severity is elevated based on visibility, precipitation, wind, and humidity.")
    elif predicted_label == "Low Risk" and input_data.get("Weather_Severity", 0) < 1.5:
        add("Weather_Severity", "Weather severity is low for this trip.")

    if input_data.get("Blackspot_Area", 0) == 1:
        add("Blackspot_Area", "The location is marked as a known blackspot area.")

    if input_data.get("Distance(mi)", 0) >= 2:
        add("Distance(mi)", "The reported accident distance is relatively long.")

    if input_data["Traffic_Signal"] == 1:
        add("Traffic_Signal", "Traffic signal areas may indicate busy intersections.")

    if input_data["Junction"] == 1:
        add("Junction", "Junctions are complex road areas with higher conflict points.")

    if input_data["Crossing"] == 1:
        add("Crossing", "Crossings may increase pedestrian and vehicle interaction.")

    if input_data["Rush_Hour"] == 1:
        add("Rush_Hour", "Rush hour traffic increases congestion and accident risk.")
    elif predicted_label == "Low Risk" and input_data["Rush_Hour"] == 0:
        add("Rush_Hour", "The trip is outside rush hour, reducing congestion risk.")

    if input_data["Weekend"] == 1:
        add("Weekend", "Weekend travel patterns may increase accident risk.")

    if input_data["Stop"] == 1:
        add("Stop", "Stop-controlled areas may involve sudden braking or vehicle conflicts.")

    if not explanations:
        explanations.append((0, "The prediction is mainly influenced by blackspot history, road complexity, and overall traffic conditions."))

    explanations = sorted(explanations, key=lambda item: item[0], reverse=True)
    return [text for _, text in explanations[:5]]


def generate_recommendations(predicted_label, explanations):
    recommendations = []

    if predicted_label == "High Risk":
        recommendations.append("Reduce speed and increase following distance.")
        recommendations.append("Improve warning signs and road safety alerts in this area.")
        recommendations.append("Authorities should consider monitoring this location as a potential blackspot.")

    elif predicted_label == "Medium Risk":
        recommendations.append("Drive carefully and monitor road/weather conditions.")
        recommendations.append("Use caution near intersections and traffic signals.")

    else:
        recommendations.append("Normal driving caution is recommended.")
        recommendations.append("Continue monitoring the area for future risk changes.")

    return recommendations
