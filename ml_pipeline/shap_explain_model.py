import pandas as pd
import joblib
import shap
import matplotlib.pyplot as plt

# Load saved model
model = joblib.load("data/xgboost_model.pkl")

# Load cleaned data
df = pd.read_csv("data/cleaned_data.csv")

# Same features used in XGBoost training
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

# Convert Severity to 3 classes:
# 0 = Low, 1 = Medium, 2 = High
df["Severity"] = df["Severity"].replace(4, 3)
df["Risk_Level"] = df["Severity"] - 1

df_model = df[features + ["Risk_Level"]].dropna()

bool_cols = ["Junction", "Traffic_Signal", "Crossing", "Stop"]
for col in bool_cols:
    df_model[col] = df_model[col].astype(int)

# Use smaller sample for SHAP speed
sample_df = df_model.sample(n=1000, random_state=42)

X_sample = sample_df[features]
y_sample = sample_df["Risk_Level"]

# Predict
predictions = model.predict(X_sample)

# Find one predicted example from each class
class_names = {
    0: "Low Risk",
    1: "Medium Risk",
    2: "High Risk"
}

selected_indices = {}

for class_id in [0, 1, 2]:
    matching_indices = X_sample.index[predictions == class_id]

    if len(matching_indices) > 0:
        selected_indices[class_id] = matching_indices[0]
    else:
        print(f"No predicted example found for {class_names[class_id]}")

# SHAP explainer
explainer = shap.TreeExplainer(model)

# Calculate SHAP values
shap_values = explainer.shap_values(X_sample)

# Global SHAP summary plot
shap.summary_plot(shap_values, X_sample, show=False)
plt.savefig("data/shap_global_summary.png", bbox_inches="tight")
plt.close()

print("Saved global SHAP summary: data/shap_global_summary.png")

# Explain one Low, Medium, High prediction
for class_id, index in selected_indices.items():
    row = X_sample.loc[[index]]
    prediction = model.predict(row)[0]

    print("\n==============================")
    print("Predicted:", class_names[prediction])
    print("Actual:", class_names[y_sample.loc[index]])
    print("==============================")

    row_position = X_sample.index.get_loc(index)

    # For multi-class model, shap_values[class_id][row_position]
    values_for_class = shap_values[:, :, prediction][row_position]

explanation = pd.DataFrame({
    "Feature": features,
    "Feature_Value": row.iloc[0].values,
    "SHAP_Value": values_for_class
})

explanation["ABS_SHAP"] = explanation["SHAP_Value"].abs()

explanation = explanation.sort_values(
    by="ABS_SHAP",
    ascending=False
)

print(explanation.head(10))

    # Save local bar plot
shap.plots.bar(
    shap.Explanation(
        values=values_for_class,
        data=row.iloc[0].values,
        feature_names=features
    ),
    max_display=10,
    show=False
)

file_name = f"data/shap_{class_names[prediction].replace(' ', '_').lower()}.png"
plt.savefig(file_name, bbox_inches="tight")
plt.close()

print("Saved local SHAP plot:", file_name)

print("\nSHAP explainability completed.")