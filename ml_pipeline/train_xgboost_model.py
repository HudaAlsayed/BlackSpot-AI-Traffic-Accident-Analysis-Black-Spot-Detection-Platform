import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score
)

from xgboost import XGBClassifier
from imblearn.over_sampling import SMOTE

# Load cleaned dataset
df = pd.read_csv("data/cleaned_data.csv")

# Target column for XGBoost
# XGBoost needs labels 0, 1, 2
# 0 = Low Risk, 1 = Medium Risk, 2 = High Risk
df["Risk_Score_Model"] = (
    (df["Severity"] - 1) * 0.8
    + df["Road_Complexity"] * 0.6
    + df["Weather_Severity"] * 0.7
    + df["Blackspot_Area"] * 1.5
    + df["Distance(mi)"].clip(upper=5) * 0.25
    + df["Bad_Weather"] * 0.8
    + df["Is_Night"] * 0.6
    + df["Rush_Hour"] * 0.4
)

df["Risk_Level"] = pd.cut(
    df["Risk_Score_Model"],
    bins=[-1, 1.8, 4.0, 999],
    labels=[0, 1, 2]
)

# Features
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

target = "Risk_Level"

# Keep needed columns
df_model = df[features + [target]].dropna()
df_model[target] = df_model[target].astype(int)

# Convert booleans to integers
bool_cols = [
    "Junction",
    "Traffic_Signal",
    "Crossing",
    "Stop"
]

for col in bool_cols:
    df_model[col] = df_model[col].astype(int)

# Sample data
sample_size = min(300000, len(df_model))

df_model = df_model.sample(
    n=sample_size,
    random_state=42
)

# Split X and y
X = df_model[features]
y = df_model[target]

# Apply SMOTE to balance classes
smote = SMOTE(random_state=42)

X, y = smote.fit_resample(X, y)

print("Balanced class counts:")
print(pd.Series(y).value_counts())

# Train/test split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# XGBoost model
model = XGBClassifier(
    n_estimators=300,
    max_depth=10,
    learning_rate=0.05,
    subsample=0.8,
    colsample_bytree=0.8,
    objective="multi:softmax",
    num_class=3,
    eval_metric="logloss",
    random_state=42,
    n_jobs=-1
)

# Train
model.fit(X_train, y_train)

# Predict
y_pred = model.predict(X_test)

# Evaluation
print("Accuracy:", accuracy_score(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(
    y_test,
    y_pred,
    target_names=["Low Risk", "Medium Risk", "High Risk"]
))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

test_cases = [
    {
        "name": "LOW TEST",
        "data": {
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
        },
    },
    {
        "name": "MEDIUM TEST",
        "data": {
            "Visibility(mi)": 5,
            "Precipitation(in)": 0.05,
            "Temperature(F)": 60,
            "Humidity(%)": 70,
            "Pressure(in)": 29,
            "Wind_Speed(mph)": 12,
            "Hour": 17,
            "Month": 9,
            "DayOfWeek": 3,
            "Is_Night": 0,
            "Junction": 1,
            "Traffic_Signal": 1,
            "Crossing": 0,
            "Stop": 0,
            "Distance(mi)": 1.5,
            "Bad_Weather": 0,
            "Rush_Hour": 1,
            "Weekend": 0,
            "Blackspot_Area": 0,
            "Road_Complexity": 2,
            "Weather_Severity": 1,
        },
    },
    {
        "name": "HIGH TEST",
        "data": {
            "Visibility(mi)": 1,
            "Precipitation(in)": 0.5,
            "Temperature(F)": 35,
            "Humidity(%)": 90,
            "Pressure(in)": 28,
            "Wind_Speed(mph)": 30,
            "Hour": 23,
            "Month": 12,
            "DayOfWeek": 5,
            "Is_Night": 1,
            "Junction": 1,
            "Traffic_Signal": 1,
            "Crossing": 1,
            "Stop": 1,
            "Distance(mi)": 5,
            "Bad_Weather": 1,
            "Rush_Hour": 1,
            "Weekend": 1,
            "Blackspot_Area": 1,
            "Road_Complexity": 4,
            "Weather_Severity": 3,
        },
    },
]

risk_labels = {0: "Low Risk", 1: "Medium Risk", 2: "High Risk"}
print("\nFixed test predictions:")
for case in test_cases:
    test_df = pd.DataFrame([case["data"]])[features]
    test_pred = int(model.predict(test_df)[0])
    print(case["name"], test_pred, risk_labels[test_pred])
    if hasattr(model, "predict_proba"):
        print("Probabilities:", model.predict_proba(test_df)[0])

# Feature importance
importance = pd.DataFrame({
    "Feature": features,
    "Importance": model.feature_importances_
}).sort_values(
    by="Importance",
    ascending=False
)

print("\nFeature Importance:")
print(importance)
print("\nFull Feature List:")
print(features)

# Save feature importance
importance.to_csv(
    "data/xgboost_feature_importance.csv",
    index=False
)

print("\nXGBoost training completed!")

# Save trained model
joblib.dump(model, "data/xgboost_model.pkl")

print("Model saved successfully!")
