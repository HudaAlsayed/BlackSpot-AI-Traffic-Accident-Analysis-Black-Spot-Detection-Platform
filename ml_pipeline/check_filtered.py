import pandas as pd

df = pd.read_csv("data/filtered_states.csv")

print("Shape:", df.shape)
print("\nFirst rows:")
print(df.head())

print("\nStates count:")
print(df["State"].value_counts())