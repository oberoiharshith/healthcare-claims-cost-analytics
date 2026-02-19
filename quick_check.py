import pandas as pd

df = pd.read_csv("data/exports/top_variance_providers.csv")
print(df.head(10).to_string(index=False))