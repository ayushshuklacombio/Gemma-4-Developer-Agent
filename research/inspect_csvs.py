import pandas as pd

for p in ["baseline_predictions.csv", "results/task_level_results.csv"]:
    try:
        df = pd.read_csv(p)
        print(f"=== {p} ({len(df)} rows) ===")
        print("Columns:", list(df.columns))
        print(df.head(3))
    except Exception as e:
        print(f"Error {p}: {e}")
