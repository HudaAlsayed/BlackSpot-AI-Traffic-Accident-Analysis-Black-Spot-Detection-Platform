import pandas as pd

file_path = "data/US_Accidents_March23.csv"
output_path = "data/filtered_states.csv"

states = ["CA", "TX", "NY"]

chunks = pd.read_csv(file_path, chunksize=100_000)

first = True

for chunk in chunks:
    chunk = chunk[chunk["State"].isin(states)]

    if not chunk.empty:
        chunk.to_csv(
            output_path,
            mode="w" if first else "a",
            header=first,
            index=False
        )
        first = False

print("Done. Filtered dataset saved!")