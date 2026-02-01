import pandas as pd
try:
    df = pd.read_csv("data/synthetic/competitive_products_dataset_with_ground_truth_multipliers.csv")
    print("Columns:", df.columns.tolist())
    print("First few rows:")
    print(df.head())
except Exception as e:
    print(e)
