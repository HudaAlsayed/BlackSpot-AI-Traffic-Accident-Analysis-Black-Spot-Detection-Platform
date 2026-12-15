from explain_prediction import explain_prediction, generate_recommendations

sample_input = {
    "Visibility(mi)": 1.5,
    "Precipitation(in)": 0.3,
    "Is_Night": 1,
    "Traffic_Signal": 1,
    "Junction": 0,
    "Crossing": 1,
    "Rush_Hour": 1,
    "Weekend": 0,
    "Stop": 0
}

predicted_label = "High Risk"

explanations = explain_prediction(sample_input, predicted_label)
recommendations = generate_recommendations(predicted_label, explanations)

print("Prediction:", predicted_label)

print("\nExplanations:")
for e in explanations:
    print("-", e)

print("\nRecommendations:")
for r in recommendations:
    print("-", r)