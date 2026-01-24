
import pandas as pd
import numpy as np
from pathlib import Path
from lightgbm import LGBMRegressor
from skforecast.recursive import ForecasterRecursiveMultiSeries
from skforecast.model_selection_multiseries import backtesting_forecaster_multiseries
from sklearn.preprocessing import StandardScaler

# 1. Load Data
data_path = Path("../data/synthetic/competitive_products_dataset_with_ground_truth_multipliers.csv")
data = pd.read_csv(data_path)
data['date'] = pd.to_datetime(data['date'])
data = data.set_index('date').asfreq('D')

# Select relevant columns
targets = ['product_a_demand', 'product_b_demand', 'product_c_demand']
exog_cols = ['promo_a', 'promo_b', 'weekend']
df = data[targets + exog_cols].copy()

# 2. Feature Engineering for Promotion Starts
# The model often struggles with the first day of promotion because lags are low (from non-promo days).
# Explicitly flagging the "start" of a promotion helps the tree model capture the transition.

def create_promo_features(df, promo_cols):
    df_feat = df.copy()
    for col in promo_cols:
        # Promo Start Flag: 1 if promo is active today but wasn't yesterday
        df_feat[f'{col}_start'] = ((df_feat[col] == 1) & (df_feat[col].shift(1) == 0)).astype(int)
        
        # Interaction with Weekend (Synergy effect)
        # Often promos on weekends have different multipliers than promos on weekdays
        df_feat[f'{col}_x_weekend'] = df_feat[col] * df_feat['weekend']
        
    return df_feat

print("Creating engineered features...")
df_extended = create_promo_features(df, ['promo_a', 'promo_b'])

# Update list of exogenous variables
new_exog_cols = ['promo_a', 'promo_b', 'weekend', 
                 'promo_a_start', 'promo_b_start', 
                 'promo_a_x_weekend', 'promo_b_x_weekend']

# Handling NaNs from shift
df_extended = df_extended.fillna(0)

# 3. Optimize Model Configuration
# - Lower learning_rate and higher n_estimators allows capturing subtle shifts better
# - min_child_samples lower helps with rare events (like promo starts)
lgbm_params = {
    'n_estimators': 500,
    'learning_rate': 0.05,
    'max_depth': 6,
    'min_child_samples': 10, # Lower this to capture "start" events which are rare
    'random_state': 42,
    'verbose': -1
}

forecaster = ForecasterRecursiveMultiSeries(
    regressor = LGBMRegressor(**lgbm_params),
    lags = 14, # 2 weeks context
    transformer_series = StandardScaler(),
    transformer_exog = StandardScaler(),
    n_jobs = -1
)

print("\nForecaster Configuration:")
print(forecaster)

# 4. Training (Example Backtest)
print("\nRunning Backtest on last 90 days...")
end_train = df_extended.index[-91]

metric, predictions = backtesting_forecaster_multiseries(
    forecaster = forecaster,
    series = df_extended[targets],
    exog = df_extended[new_exog_cols],
    steps = 7,
    metric = 'mean_squared_error',
    initial_train_size = len(df_extended[:end_train]),
    refit = False,
    verbose = False,
    show_progress = True
)

print("\nBacktest Results (MSE):")
print(metric)

# Analyze Promo Start Error specifically
# (This requires aligning predictions with ground truth promo starts, usually done in analysis)
print("\nOptimization Tip: Compare 'promo_a_start' days error vs overall error.")
