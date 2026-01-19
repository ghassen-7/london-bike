import pandas as pd
df = pd.read_csv('outputs/stations_enriched.csv')
missing = df[df.isna().any(axis=1)]
print(f"Stations with missing data: {len(missing)}")
if len(missing) > 0:
    print(missing)
