import pandas as pd
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler

# Load dataset
df = pd.read_csv("data/dbscan_sample.csv")

# Use coordinates only
X = df[["Start_Lat", "Start_Lng"]]

# Normalize coordinates
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Run DBSCAN
dbscan = DBSCAN(
    eps=0.05,
    min_samples=15
)

clusters = dbscan.fit_predict(X_scaled)

# Add cluster labels
df["Cluster"] = clusters

# Save results
df.to_csv("data/dbscan_results.csv", index=False)

# Show results
print(df["Cluster"].value_counts())

print("\nNumber of clusters:",
      len(set(clusters)) - (1 if -1 in clusters else 0))

print("\nNoise points:",
      list(clusters).count(-1))