import pandas as pd

# Load cleaned dataset
df = pd.read_csv("data/cleaned_data.csv")

# Keep only coordinates + severity
dbscan_df = df[[
    "Start_Lat",
    "Start_Lng",
    "Severity",
    "Visibility(mi)",
    "Precipitation(in)",
    "Is_Night",
    "Hour"
]]

# Remove missing values
dbscan_df = dbscan_df.dropna()

# Take sample for performance
dbscan_sample = dbscan_df.sample(
    n=10000,
    random_state=42
)

# Save sample
dbscan_sample.to_csv(
    "data/dbscan_sample.csv",
    index=False
)

print("DBSCAN sample shape:", dbscan_sample.shape)
print("DBSCAN dataset ready!")