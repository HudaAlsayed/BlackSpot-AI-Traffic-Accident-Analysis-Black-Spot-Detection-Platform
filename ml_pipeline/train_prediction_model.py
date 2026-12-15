import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix

# 1. Load cleaned data
df = pd.read_csv("data/cleaned_data.csv")

# 2. Create binary risk level
# 0 = Low/Medium Risk  (Severity 1 or 2)
# 1 = High Risk        (Severity 3 or 4)
df["Risk_Level"] = df["Severity"].apply(lambda x: 0 if x in [1, 2] else 1)

# 3. Select features
features = [
    "Start_Lat",
    "Start_Lng",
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
]

target = "Risk_Level"

# 4. Keep only needed columns
df_model = df[features + [target]].dropna()

# 5. Convert boolean columns to 0/1
bool_cols = ["Junction", "Traffic_Signal", "Crossing", "Stop"]

for col in bool_cols:
    df_model[col] = df_model[col].astype(int)

# 6. Sample data for faster training
sample_size = min(300000, len(df_model))
df_model = df_model.sample(n=sample_size, random_state=42)

# 7. Split X and y
X = df_model[features]
y = df_model[target]

# 8. Train/test split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)



# 9. Train Random Forest
model = RandomForestClassifier(
    n_estimators=300,
    max_depth=25,
    min_samples_split=5,
    min_samples_leaf=2,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

# 10. Predict
y_pred = model.predict(X_test)

# 11. Evaluate
print("Accuracy:", accuracy_score(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(
    y_test,
    y_pred,
    target_names=["Low/Medium Risk", "High Risk"]
))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# 12. Feature importance
importance = pd.DataFrame({
    "Feature": features,
    "Importance": model.feature_importances_
}).sort_values(by="Importance", ascending=False)

print("\nFeature Importance:")
print(importance)

# 13. Save feature importance
importance.to_csv("data/feature_importance.csv", index=False)

print("\nModel training completed!")
print("Feature importance saved to data/feature_importance.csv")