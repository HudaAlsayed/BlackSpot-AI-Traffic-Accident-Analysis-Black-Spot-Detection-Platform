import pandas as pd
import folium

# Load DBSCAN results
df = pd.read_csv("data/dbscan_results.csv")
df = df[df["Cluster"] != -1].copy()

cluster_stats = df.groupby("Cluster").agg(
    latitude=("Start_Lat", "mean"),
    longitude=("Start_Lng", "mean"),
    severity=("Severity", "mean"),
    accident_count=("Cluster", "size")
).reset_index()

def risk_level(severity, accident_count):
    if severity >= 2.5 or accident_count >= 500:
        return "High Risk"
    if severity >= 1.8 or accident_count >= 100:
        return "Medium Risk"
    return "Low Risk"

cluster_stats["Risk_Level"] = cluster_stats.apply(
    lambda row: risk_level(row["severity"], row["accident_count"]),
    axis=1
)

cluster_risk = dict(zip(cluster_stats["Cluster"], cluster_stats["Risk_Level"]))
cluster_severity = dict(zip(cluster_stats["Cluster"], cluster_stats["severity"]))
cluster_count = dict(zip(cluster_stats["Cluster"], cluster_stats["accident_count"]))

# Create base map
m = folium.Map(
    location=[37, -95],
    zoom_start=4
)

# Colors match the authority risk legend
colors = {
    "High Risk": "#e63946",
    "Medium Risk": "#f4a261",
    "Low Risk": "#2ec4b6"
}

# Plot points
for _, row in df.iterrows():

    cluster = int(row["Cluster"])
    risk = cluster_risk.get(cluster, "Low Risk")
    color = colors[risk]
    severity = cluster_severity.get(cluster, row["Severity"])
    accident_count = cluster_count.get(cluster, 1)
    popup = (
        f"<b>Cluster ID:</b> {cluster}<br>"
        f"<b>Risk level:</b> {risk}<br>"
        f"<b>Average severity:</b> {severity:.2f}<br>"
        f"<b>Accident count:</b> {accident_count}"
    )

    folium.CircleMarker(
        location=[
            row["Start_Lat"],
            row["Start_Lng"]
        ],
        radius=3,
        color=color,
        fill=True,
        fill_color=color,
        fill_opacity=0.7,
        popup=folium.Popup(popup, max_width=260)
    ).add_to(m)

# Save map
m.save("data/blackspots_map.html")

print("Blackspot map created!")
