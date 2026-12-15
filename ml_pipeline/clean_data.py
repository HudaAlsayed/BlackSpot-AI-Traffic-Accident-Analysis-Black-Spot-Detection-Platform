import pandas as pd

# Load filtered dataset
df = pd.read_csv("data/filtered_states.csv")

# Features to keep
selected_features = [
    "Severity",
    "Start_Lat",
    "Start_Lng",
    "State",
    "City",
    "Start_Time",
    "Sunrise_Sunset",
    "Temperature(F)",
    "Humidity(%)",
    "Pressure(in)",
    "Visibility(mi)",
    "Wind_Speed(mph)",
    "Precipitation(in)",
    "Weather_Condition",
    "Junction",
    "Traffic_Signal",
    "Crossing",
    "Stop",
    "Distance(mi)"
]

# Keep only selected columns
df = df[selected_features]

# Remove rows with too many missing important values
df = df.dropna(subset=[
    "Start_Lat",
    "Start_Lng",
    "Severity",
    "Visibility(mi)"
])

# Fill some missing weather values
df["Precipitation(in)"] = df["Precipitation(in)"].fillna(0)
df["Wind_Speed(mph)"] = df["Wind_Speed(mph)"].fillna(
    df["Wind_Speed(mph)"].median()
)

# Convert time column
df["Start_Time"] = pd.to_datetime(df["Start_Time"], format="mixed", errors="coerce")
# Extract useful time features
df["Hour"] = df["Start_Time"].dt.hour
df["Month"] = df["Start_Time"].dt.month
df["DayOfWeek"] = df["Start_Time"].dt.dayofweek

# Convert day/night
df["Is_Night"] = df["Sunrise_Sunset"].map({
    "Night": 1,
    "Day": 0
})

# Bad weather feature
df["Bad_Weather"] = (
    (df["Visibility(mi)"] < 2) |
    (df["Precipitation(in)"] > 0.1)
).astype(int)

# Rush hour feature
df["Rush_Hour"] = (
    ((df["Hour"] >= 7) & (df["Hour"] <= 9)) |
    ((df["Hour"] >= 16) & (df["Hour"] <= 18))
).astype(int)

# Weekend feature
df["Weekend"] = (
    df["DayOfWeek"] >= 5
).astype(int)

# Road complexity feature
df["Road_Complexity"] = (
    df["Junction"]
    + df["Traffic_Signal"]
    + df["Crossing"]
    + df["Stop"]
)

# Weather severity feature
df["Weather_Severity"] = (
    (1 / (df["Visibility(mi)"] + 1)) * 3
    + df["Precipitation(in)"] * 2
    + df["Wind_Speed(mph)"] * 0.05
    + df["Humidity(%)"] * 0.01
)

# Create risk score
df["Risk_Score"] = (
    df["Severity"] * 3
    + (1 / (df["Visibility(mi)"] + 1))
    + df["Precipitation(in)"] * 2
    + df["Is_Night"] * 1.5
)
# Add Blackspot_Area feature
# If the accident is in a detected DBSCAN cluster, mark it as 1
# If not, mark it as 0

try:
    dbscan_results = pd.read_csv("data/dbscan_results.csv")

    blackspot_locations = set(
        zip(
            dbscan_results[dbscan_results["Cluster"] != -1]["Start_Lat"],
            dbscan_results[dbscan_results["Cluster"] != -1]["Start_Lng"]
        )
    )

    df["Blackspot_Area"] = df.apply(
        lambda row: 1 if (row["Start_Lat"], row["Start_Lng"]) in blackspot_locations else 0,
        axis=1
    )

except FileNotFoundError:
    df["Blackspot_Area"] = 0

# Save cleaned dataset
df.to_csv("data/cleaned_data.csv", index=False)

print("Cleaned dataset shape:", df.shape)
print("Data cleaning completed!")