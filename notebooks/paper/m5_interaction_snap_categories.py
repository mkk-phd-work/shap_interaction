# %% [markdown]
# # Converted from m5_interaction_snap_categories.ipynb
# 

# %% [markdown]
# # M5 SHAP Interaction Analysis: SNAP Days Impact Across Product Categories
#
# This notebook explores how SNAP (Supplemental Nutrition Assistance Program) days impact sales across different product categories in the M5 dataset using TreeSHAP-IQ interactions. We analyze category-specific SNAP effects, temporal interactions, and state-level variations.

# %%
# Core imports
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import shapiq
from lightgbm import LGBMRegressor
from skforecast.recursive import ForecasterRecursiveMultiSeries
from sklearn.preprocessing import StandardScaler
import pickle
import json
from datetime import datetime
from collections import Counter
from tqdm.auto import tqdm
import time
import warnings
warnings.filterwarnings('ignore')

# Set plotting style
sns.set_style('whitegrid')
plt.rcParams['figure.figsize'] = (14, 6)

print("✓ Core libraries imported successfully")

# %%
# Experiment configuration for SNAP category analysis
EXPERIMENT_NAME = "m5_snap_category_interaction_analysis"
RESULTS_DIR = Path("results") / EXPERIMENT_NAME
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# Data paths
DATA_PATH = RESULTS_DIR / "training_data.pkl"
SHAP_SNAP_PATH = RESULTS_DIR / "snap_interactions.pkl"
CATEGORY_RESULTS_PATH = RESULTS_DIR / "category_snap_results.csv"
METADATA_PATH = RESULTS_DIR / "experiment_metadata.json"

# Product categories to analyze
TARGET_CATEGORIES = ['FOODS', 'HOBBIES', 'HOUSEHOLD']  # Can be expanded
TARGET_STATES = ['CA', 'TX', 'WI']

# Configuration
MIN_ITEMS_PER_CATEGORY = 10  # Minimum items for meaningful category analysis

print(f"Experiment: {EXPERIMENT_NAME}")
print(f"Results directory: {RESULTS_DIR}")
print(f"Target categories: {TARGET_CATEGORIES}")
print(f"Target states: {TARGET_STATES}")

# Helper functions for checkpointing
def save_checkpoint(obj, path, description):
    """Save object to pickle file"""
    with open(path, 'wb') as f:
        pickle.dump(obj, f, protocol=pickle.HIGHEST_PROTOCOL)
    size_mb = path.stat().st_size / (1024 * 1024)
    print(f"✓ Saved {description}: {path.name} ({size_mb:.2f} MB)")

def load_checkpoint(path, description):
    """Load object from pickle file"""
    if not path.exists():
        return None
    with open(path, 'rb') as f:
        obj = pickle.load(f)
    size_mb = path.stat().st_size / (1024 * 1024)
    print(f"✓ Loaded {description}: {path.name} ({size_mb:.2f} MB)")
    return obj

def save_metadata(metadata):
    """Save experiment metadata as JSON"""
    with open(METADATA_PATH, 'w') as f:
        json.dump(metadata, f, indent=2, default=str)
    print(f"✓ Saved metadata: {METADATA_PATH.name}")

print("✓ Experiment tracking initialized")

# %% [markdown]
# ## 1. Load M5 Dataset and Filter by Product Category
#
# Load M5 sales, calendar, and price data. Filter to specific product categories and create category mapping.

# %%
# Load M5 data files
data_path = Path(r"E:\repos\shap_interaction\data\sample\m5-forecasting-accuracy")

# Load calendar (features)
calendar = pd.read_csv(data_path / "calendar.csv")
print(f"Calendar shape: {calendar.shape}")

# Load sales data
sales = pd.read_csv(data_path / "sales_train_validation.csv")
print(f"Sales shape: {sales.shape}")

# Load prices
prices = pd.read_csv(data_path / "sell_prices.csv")
print(f"Prices shape: {prices.shape}")

# Display available departments and categories
print(f"\nDepartments: {sales['dept_id'].nunique()}")
print(f"Categories: {sales['cat_id'].nunique()}")
print(f"\nUnique categories: {sales['cat_id'].unique()}")
print(f"\nCategory distribution:")
print(sales['cat_id'].value_counts())

# Create category-to-department mapping
category_mapping = sales[['cat_id', 'dept_id']].drop_duplicates().set_index('cat_id')['dept_id'].to_dict()
print(f"\nCategory to Department mapping: {category_mapping}")

# %%
# Filter to target categories and focus on FOOD only
# Use the category column directly (cat_id)
category_items = sales.groupby('cat_id')['item_id'].count().reset_index()
category_items.columns = ['category', 'n_items']
category_items = category_items.sort_values('n_items', ascending=False)

print("Category item counts:")
print(category_items)

# For this analysis, let's focus on FOOD categories only
food_categories = category_items[category_items['category'].str.contains('FOODS')]['category'].tolist()
TARGET_CATEGORIES = food_categories[:3]  # Top 3 food categories
print(f"\nAnalyzing FOOD categories: {TARGET_CATEGORIES}")

# Create category mapping for display
category_display = {
    'FOODS_1': 'Foods - Grocery',
    'FOODS_2': 'Foods - Frozen',
    'FOODS_3': 'Foods - Dairy',
    'HOUSEHOLD_1': 'Household - Supplies',
    'HOBBIES_1': 'Hobbies - Books',
    'HOBBIES_2': 'Hobbies - Sports'
}

# Get items for each category
items_by_category = {}
for category in TARGET_CATEGORIES:
    items = sales[sales['cat_id'] == category]['item_id'].unique()
    items_by_category[category] = items
    print(f"{category}: {len(items)} items")

# %% [markdown]
# ## 2. Feature Engineering with SNAP and State-based Series
#
# Create engineered features for all food items aggregated by state, creating 3 time series: FOOD_CA, FOOD_TX, FOOD_WI.


# %%
# Function to prepare data for state-based FOOD category analysis
def prepare_state_food_data(sales_df, calendar_df, prices_df):
    """
    Prepare aggregated food sales data by state
    Creates 3 series: FOOD_CA, FOOD_TX, FOOD_WI (all food items aggregated by state)
    """
    # Filter sales to FOOD categories only
    food_sales = sales_df[sales_df['cat_id'].str.contains('FOODS')].copy()
    
    # Melt to long format
    id_cols = ['id', 'item_id', 'dept_id', 'cat_id', 'store_id', 'state_id']
    day_cols = [col for col in food_sales.columns if col.startswith('d_')]
    
    sales_long = food_sales.melt(
        id_vars=id_cols,
        value_vars=day_cols,
        var_name='d',
        value_name='sales'
    )
    
    # Merge with calendar
    df = sales_long.merge(calendar_df, on='d', how='left')
    df['date'] = pd.to_datetime(df['date'])
    
    # Merge with prices
    df = df.merge(
        prices_df,
        on=['store_id', 'item_id', 'wm_yr_wk'],
        how='left'
    )
    
    # Feature engineering
    df = df.sort_values(['item_id', 'store_id', 'date']).reset_index(drop=True)
    
    # Temporal features
    df['day_of_week'] = df['date'].dt.dayofweek
    df['month'] = df['date'].dt.month
    df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
    
    # Event features
    df['has_event'] = (~df['event_name_1'].isna()).astype(int)
    df['is_sporting_event'] = (df['event_type_1'] == 'Sporting').astype(int)
    df['is_cultural_event'] = (df['event_type_1'] == 'Cultural').astype(int)
    df['is_national_event'] = (df['event_type_1'] == 'National').astype(int)
    df['is_religious_event'] = (df['event_type_1'] == 'Religious').astype(int)
    
    # SNAP features (one-hot for each state)
    df['snap_CA'] = df['snap_CA']
    df['snap_TX'] = df['snap_TX']
    df['snap_WI'] = df['snap_WI']
    df['any_snap'] = ((df['snap_CA'] == 1) | (df['snap_TX'] == 1) | (df['snap_WI'] == 1)).astype(int)
    
    # Price features
    df['sell_price'] = df.groupby(['item_id', 'store_id'])['sell_price'].ffill()
    df['price_lag_1'] = df.groupby(['item_id', 'store_id'])['sell_price'].shift(1)
    df['price_change'] = df['sell_price'] - df['price_lag_1']
    df['price_decreased'] = (df['price_change'] < 0).astype(int)
    df['price_increased'] = (df['price_change'] > 0).astype(int)
    
    # Aggregate to state-date level (ALL FOOD ITEMS)
    agg_cols = {
        'sales': 'sum',
        'sell_price': 'mean',
        'snap_CA': 'max',
        'snap_TX': 'max',
        'snap_WI': 'max',
        'any_snap': 'max',
        'is_weekend': 'max',
        'has_event': 'max',
        'is_sporting_event': 'max',
        'is_cultural_event': 'max',
        'is_national_event': 'max',
        'is_religious_event': 'max',
        'price_decreased': 'max',
        'price_increased': 'max'
    }
    
    df_agg = df.groupby(['state_id', 'd', 'date'], as_index=False).agg(agg_cols)
    
    # Use training period (first 1700 days)
    df_agg['d_num'] = df_agg['d'].str.extract(r'd_(\d+)', expand=False).astype(int)
    df_train = df_agg[df_agg['d_num'] <= 1700].copy()
    
    return df_train

# Prepare data aggregated by state
print("Preparing food sales data aggregated by state...\n")
state_food_data = prepare_state_food_data(sales, calendar, prices)

print(f"State-Food data shape: {state_food_data.shape}")
print(f"Date range: {state_food_data['date'].min()} to {state_food_data['date'].max()}")
print(f"States: {state_food_data['state_id'].unique()}")

# Store for reference
STATE_SERIES_NAMES = ['FOOD_CA', 'FOOD_TX', 'FOOD_WI']
STATE_TO_ABBR = {'CA': 'FOOD_CA', 'TX': 'FOOD_TX', 'WI': 'FOOD_WI'}

print(f"\n✓ State-based food data preparation complete")
print(f"  Series names: {STATE_SERIES_NAMES}")


# %%
# Visualize SNAP distribution by state for food category
print("SNAP Distribution for Food Category by State:\n")

snap_summary = []
for state in TARGET_STATES:
    state_data = state_food_data[state_food_data['state_id'] == state]
    snap_col = f'snap_{state}'
    snap_days = state_data[snap_col].sum()
    total_days = len(state_data)
    pct = snap_days / total_days * 100 if total_days > 0 else 0
    
    snap_summary.append({
        'State': state,
        'SNAP_Days': snap_days,
        'Total_Days': total_days,
        'SNAP_Percentage': pct
    })
    
    print(f"{STATE_TO_ABBR[state]}: {snap_days} SNAP days out of {total_days} ({pct:.1f}%)")

snap_summary_df = pd.DataFrame(snap_summary)

# Visualize
fig, ax = plt.subplots(figsize=(10, 5))
colors = ['#e74c3c', '#3498db', '#2ecc71']
bars = ax.bar(snap_summary_df['State'], snap_summary_df['SNAP_Percentage'], color=colors)
ax.set_title('SNAP Days Percentage by State (Food Category)', fontsize=12, fontweight='bold')
ax.set_ylabel('SNAP Days (%)')
ax.set_xlabel('State')
ax.set_ylim(0, 100)

# Add value labels on bars
for bar in bars:
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height,
            f'{height:.1f}%', ha='center', va='bottom', fontsize=11)

plt.tight_layout()
plt.show()

print("\n✓ SNAP distribution visualized")


# %% [markdown]
# ## 3. Train Multi-Series Forecaster for Food by State
#
# Create a single ForecasterRecursiveMultiSeries with 3 state-based food series (FOOD_CA, FOOD_TX, FOOD_WI) and train LightGBM model.


# %%
# Train single multi-series forecaster for all states (food category)
print("Training multi-series forecaster for FOOD category across states...\n")

lgbm_params = {
    'n_estimators': 300,
    'max_depth': 6,
    'learning_rate': 0.05,
    'num_leaves': 31,
    'random_state': 42,
    'verbose': -1
}

# Prepare series (state-based food sales)
df_food = state_food_data
series_df = df_food.pivot(index='date', columns='state_id', values='sales')
series_df = series_df.sort_index()[TARGET_STATES]
series_df.columns = STATE_SERIES_NAMES  # Rename to FOOD_CA, FOOD_TX, FOOD_WI
series_df.index.freq = 'D'

print(f"Series shape: {series_df.shape}")
print(f"Series names: {list(series_df.columns)}")
print(f"Date range: {series_df.index.min()} to {series_df.index.max()}\n")

# Prepare exogenous features (state-specific)
exog_dict = {}
for state, series_name in zip(TARGET_STATES, STATE_SERIES_NAMES):
    state_data = df_food[df_food['state_id'] == state].set_index('date').sort_index()
    exog_dict[series_name] = state_data[[
        'snap_CA', 'snap_TX', 'snap_WI',
        'is_weekend', 'has_event',
        'is_sporting_event', 'is_cultural_event',
        'is_national_event', 'is_religious_event',
        'price_decreased', 'price_increased'
    ]].copy()

# Create and train forecaster
forecaster = ForecasterRecursiveMultiSeries(
    regressor=LGBMRegressor(**lgbm_params),
    lags=[1, 2, 7],
    encoding='ordinal',
    transformer_series=StandardScaler(),
)

print("Training forecaster...")
forecaster.fit(
    series=series_df,
    exog=exog_dict,
    store_in_sample_residuals=True
)

# Extract training features
X_train, y_train = forecaster.create_train_X_y(
    series=series_df,
    exog=exog_dict
)

feature_order = list(X_train.columns)

print(f"\n✓ Forecaster trained successfully!")
print(f"  Training instances: {X_train.shape[0]}")
print(f"  Features: {X_train.shape[1]}")
print(f"  Feature names: {feature_order}")

# Store forecaster info
forecaster_info = {
    'forecaster': forecaster,
    'X_train': X_train,
    'series_df': series_df,
    'exog_dict': exog_dict,
    'feature_order': feature_order,
    'state_food_data': df_food
}


# %% [markdown]
# ## 4. Initialize TreeSHAP-IQ Explainer
#
# Initialize TreeExplainer for the food forecaster and compute 2nd-order interactions.


# %%
# Initialize TreeSHAP-IQ explainer
print("Initializing TreeSHAP-IQ explainer for food forecaster...\n")

explainer = shapiq.TreeExplainer(
    model=forecaster.regressor,
    max_order=2,
    interaction_type="SII"
)

print(f"✓ TreeExplainer initialized successfully")
print(f"  Model type: {type(forecaster.regressor).__name__}")
print(f"  Features in model: {X_train.shape[1]}")


# %%
# Compute SNAP interactions for each state
print("Computing TreeSHAP-IQ interactions for each state (SNAP focus)...\n")

# Check if results already exist to save time
if SHAP_SNAP_PATH.exists():
    print(f"✓ Loading existing SNAP interactions from {SHAP_SNAP_PATH}...")
    snap_results_df = pd.read_pickle(SHAP_SNAP_PATH)
    print(f"  Loaded {len(snap_results_df)} interactions")
else:
    snap_interaction_results = []
    snap_features = ['snap_CA', 'snap_TX', 'snap_WI', 'any_snap']

    for state, series_name in zip(TARGET_STATES, STATE_SERIES_NAMES):
        print(f"Computing interactions for {series_name}...")
        
        # Find SNAP feature indices
        snap_indices = [i for i, f in enumerate(feature_order) if f in snap_features]
        print(f"  SNAP feature indices: {snap_indices}, features: {[feature_order[i] for i in snap_indices]}")
        
        df_state = state_food_data[state_food_data['state_id'] == state]
        
        # Sample instances with SNAP days
        snap_dates = df_state[df_state[f'snap_{state}'] == 1]['date'].unique()
        event_dates = df_state[df_state['has_event'] == 1]['date'].unique()
        important_dates = np.union1d(snap_dates, event_dates)
        
        print(f"  Found {len(snap_dates)} SNAP days, {len(event_dates)} event days, {len(important_dates)} total important dates")
        
        # Filter to important dates
        X_sample = X_train[X_train.index.isin(important_dates)]
        
        print(f"  X_train shape: {X_train.shape}, X_sample shape: {X_sample.shape}")
        print(f"  Sample series_id values: {X_sample['_level_skforecast'].unique()[:5] if len(X_sample) > 0 else 'No samples'}")
        
        # Sample down if too large
        if len(X_sample) > 100:
            X_sample = X_sample.sample(n=100, random_state=42)
        
        print(f"  Analyzing {len(X_sample)} SNAP/event instances...")
        
        start_time = time.time()
        
        # Compute interactions - process ALL instances in the sample
        count_processed = 0
        for idx, (date, row) in enumerate(tqdm(X_sample.iterrows(), total=len(X_sample), desc=f"  {series_name}", leave=False)):
            try:
                instance_array = row[feature_order].values.flatten()
                
                # Get SHAP interactions
                interaction_values = explainer.explain(instance_array)
                interactions_dict = interaction_values.interactions
                
                # Extract SNAP interactions
                for snap_idx in snap_indices:
                    snap_feature = feature_order[snap_idx]
                    
                    # Find interactions with SNAP features
                    for feature_pair, interaction_val in interactions_dict.items():
                        if len(feature_pair) == 2 and snap_idx in feature_pair:
                            other_idx = feature_pair[0] if feature_pair[1] == snap_idx else feature_pair[1]
                            other_feature = feature_order[other_idx]
                            
                            snap_interaction_results.append({
                                'state': state,
                                'series_name': series_name,
                                'date': date,
                                'snap_feature': snap_feature,
                                'other_feature': other_feature,
                                'interaction_strength': abs(interaction_val),
                                'signed_interaction': interaction_val
                            })
                
                count_processed += 1
            
            except Exception as e:
                print(f"    Error processing instance at {date}: {str(e)}")
                continue
        
        elapsed = time.time() - start_time
        state_interactions = len([r for r in snap_interaction_results if r['state'] == state])
        print(f"  ✓ Processed {count_processed} instances, computed {state_interactions} SNAP interactions in {elapsed:.1f}s")

    # Create results DataFrame
    snap_results_df = pd.DataFrame(snap_interaction_results)
    print(f"\n✓ Total SNAP interactions computed: {len(snap_results_df)}")
    
    # Save results
    print(f"Saving new results to {SHAP_SNAP_PATH}...")
    snap_results_df.to_pickle(SHAP_SNAP_PATH)
    print(f"  ✓ Saved {len(snap_results_df)} interactions")

if len(snap_results_df) > 0:
    print(f"\nTop 10 strongest SNAP interactions:")
    print(snap_results_df.nlargest(10, 'interaction_strength')[['state', 'snap_feature', 'other_feature', 'interaction_strength']])
else:
    print("\n⚠ WARNING: No SNAP interactions found! Check data and feature indices.")


# %% [markdown]
# ## 5. Analyze SNAP Effects Across States
#
# Aggregate and compare SNAP interaction strength across states for food category.


# %%
# Aggregate SNAP interactions by state
print("Analyzing SNAP interactions by state...\n")

# Summary statistics by state
state_summary = snap_results_df.groupby('state').agg({
    'interaction_strength': ['mean', 'std', 'max', 'count'],
    'signed_interaction': 'mean'
}).round(4)

print("SNAP Interaction Statistics by State:")
print(state_summary)

# Most common SNAP feature interactions
print("\n\nMost Common SNAP Feature Interactions:")
for state, series_name in zip(TARGET_STATES, STATE_SERIES_NAMES):
    state_data = snap_results_df[snap_results_df['state'] == state]
    print(f"\n{series_name} ({state}):")
    
    feature_pairs = state_data.groupby(['snap_feature', 'other_feature']).agg({
        'interaction_strength': ['mean', 'count']
    }).round(4).sort_values(('interaction_strength', 'mean'), ascending=False)
    
    print(feature_pairs.head(10))

# Compare SNAP feature importance across states
snap_feature_importance = snap_results_df.groupby(['state', 'snap_feature']).agg({
    'interaction_strength': ['mean', 'count']
}).round(4)

print("\n\nSNAP Feature Interaction Strength by State:")
print(snap_feature_importance)


# %%
# Categorize which states are most SNAP-sensitive
print("\nSNAP Sensitivity Analysis by State:")
print("="*70)

snap_sensitivity = snap_results_df.groupby('state').agg({
    'interaction_strength': 'mean',
    'signed_interaction': 'mean'
}).round(4).sort_values('interaction_strength', ascending=False)

snap_sensitivity['rank'] = range(1, len(snap_sensitivity) + 1)
print(snap_sensitivity)

print("\n✓ State SNAP sensitivity ranking:")
for state in snap_sensitivity.index:
    series_name = STATE_TO_ABBR[state]
    print(f"  {state} ({series_name}): avg interaction = {snap_sensitivity.loc[state, 'interaction_strength']:.4f}")


# %% [markdown]
# ## 6. Visualize SNAP-Feature Interactions by State
#
# Create heatmaps and comparison plots showing how SNAP interacts with other features across states.


# %%
# Create heatmaps of SNAP interactions for each state
fig, axes = plt.subplots(1, len(TARGET_STATES), figsize=(16, 4))
if len(TARGET_STATES) == 1:
    axes = [axes]

for idx, (state, series_name) in enumerate(zip(TARGET_STATES, STATE_SERIES_NAMES)):
    # Get data for this state
    state_data = snap_results_df[snap_results_df['state'] == state]
    
    # Create pivot table: SNAP features vs other features
    pivot = state_data.pivot_table(
        index='snap_feature',
        columns='other_feature',
        values='interaction_strength',
        aggfunc='mean'
    )
    
    # Create heatmap
    sns.heatmap(pivot, annot=True, fmt='.3f', cmap='RdYlGn_r', ax=axes[idx], cbar_kws={'label': 'Interaction'})
    axes[idx].set_title(f'{series_name} ({state})\nSNAP-Feature Interactions')
    axes[idx].set_xlabel('Other Feature')
    axes[idx].set_ylabel('SNAP Feature')

plt.tight_layout()
plt.show()

# Save figure
fig_path = RESULTS_DIR / 'snap_interactions_heatmap_by_state.png'
fig.savefig(fig_path, dpi=300, bbox_inches='tight')
print(f"✓ Saved heatmap to {fig_path}")


# %%
# Create comparison visualization: SNAP interaction strength across states
fig, ax = plt.subplots(figsize=(10, 6))

# Get mean interaction strength for each (state, SNAP feature) pair
snap_state_strength = snap_results_df.groupby(['state', 'snap_feature'])['interaction_strength'].mean().unstack(fill_value=0)

# Reorder to use STATE_SERIES_NAMES for labels
snap_state_strength.index = [STATE_TO_ABBR[state] for state in snap_state_strength.index]

snap_state_strength.plot(kind='bar', ax=ax) 
ax.set_title('Average SNAP-Feature Interaction Strength by State', fontsize=12, fontweight='bold')
ax.set_ylabel('Average Interaction Strength')
ax.set_xlabel('State (Food Series)')
ax.legend(title='SNAP Feature', bbox_to_anchor=(1.05, 1), loc='upper left')
plt.xticks(rotation=0)
plt.tight_layout()
plt.show()

# Save figure
fig_path = RESULTS_DIR / 'snap_interactions_comparison_by_state.png'
fig.savefig(fig_path, dpi=300, bbox_inches='tight')
print(f"✓ Saved comparison plot to {fig_path}")


# %% [markdown]
# ## 7. Export State-Level SNAP Interaction Results
#
# Save aggregated results and generate summary statistics for analysis.


# %%
# Visualize SNAP interaction strength by state
print("SNAP Interaction Strength by State (Food Category):")
print("="*70)

state_analysis = snap_results_df.groupby('state').agg({
    'interaction_strength': ['mean', 'std', 'max', 'count']
}).round(4)

print(state_analysis)

# Create visualization comparing states
fig, ax = plt.subplots(figsize=(10, 6))

state_strength = snap_results_df.groupby('state')['interaction_strength'].mean().sort_values(ascending=False)

# Map to series names for display
state_labels = [STATE_TO_ABBR[state] for state in state_strength.index]
colors = ['#e74c3c', '#3498db', '#2ecc71']

bars = ax.bar(state_labels, state_strength.values, color=colors)
ax.set_title('Average SNAP Interaction Strength by State\n(Food Category)', fontsize=12, fontweight='bold')
ax.set_ylabel('Average SNAP Interaction Strength')
ax.set_xlabel('State')

# Add value labels on bars
for bar, value in zip(bars, state_strength.values):
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height,
            f'{value:.4f}', ha='center', va='bottom', fontsize=11)

plt.tight_layout()
plt.show()

# Save figure
fig_path = RESULTS_DIR / 'snap_interactions_by_state.png'
fig.savefig(fig_path, dpi=300, bbox_inches='tight')
print(f"\n✓ Saved state comparison plot to {fig_path}")


# %% [markdown]
# ## 8. Export and Summarize Results
#
# Export detailed results and generate comprehensive summary statistics.


# %%
# Export detailed results
print("Exporting SNAP interaction analysis results...\n")

# Save full interaction results
snap_results_export_path = RESULTS_DIR / 'snap_interactions_detailed.csv'
snap_results_df.to_csv(snap_results_export_path, index=False)
print(f"✓ Saved detailed interactions to {snap_results_export_path}")

# Create summary report
summary_report = {
    'Total SNAP Interactions Analyzed': len(snap_results_df),
    'States Analyzed': len(TARGET_STATES),
    'Series Names': STATE_SERIES_NAMES,
    'Average Interaction Strength': float(snap_results_df['interaction_strength'].mean()),
    'Max Interaction Strength': float(snap_results_df['interaction_strength'].max()),
    'Most Common SNAP Feature': snap_results_df['snap_feature'].value_counts().index[0]
}

# Save summary
summary_path = RESULTS_DIR / 'snap_analysis_summary.json'
with open(summary_path, 'w') as f:
    json.dump(summary_report, f, indent=2)
print(f"✓ Saved summary report to {summary_path}")

# Print summary
print("\n" + "="*70)
print("SNAP INTERACTION ANALYSIS SUMMARY")
print("="*70)
for key, value in summary_report.items():
    print(f"{key:.<50} {value}")
print("="*70)


# %%
# Create comprehensive state comparison table
print("\n\nDETAILED STATE COMPARISON - SNAP IMPORTANCE")
print("="*80)

state_comparison = []
for state, series_name in zip(TARGET_STATES, STATE_SERIES_NAMES):
    state_data = snap_results_df[snap_results_df['state'] == state]
    
    state_comparison.append({
        'State': state,
        'Series_Name': series_name,
        'Total_Interactions': len(state_data),
        'Avg_Interaction_Strength': state_data['interaction_strength'].mean(),
        'Max_Interaction_Strength': state_data['interaction_strength'].max(),
        'Median_Interaction_Strength': state_data['interaction_strength'].median(),
        'Std_Interaction_Strength': state_data['interaction_strength'].std(),
        'Positive_Interactions_%': (state_data['signed_interaction'] > 0).sum() / len(state_data) * 100
    })

comparison_df = pd.DataFrame(state_comparison)
comparison_df = comparison_df.sort_values('Avg_Interaction_Strength', ascending=False)

print(comparison_df.to_string(index=False))
print("="*80)

# Save comparison table
comparison_export_path = RESULTS_DIR / 'state_snap_comparison.csv'
comparison_df.to_csv(comparison_export_path, index=False)
print(f"\n✓ Saved state comparison to {comparison_export_path}")

# Create key insights
print("\n\nKEY INSIGHTS - SNAP IMPACT ANALYSIS BY STATE")
print("="*80)

print("\n1. SNAP SENSITIVITY RANKING:")
for idx, row in comparison_df.iterrows():
    rank = idx + 1
    print(f"   {rank}. {row['Series_Name']:12s} ({row['State']}): {row['Avg_Interaction_Strength']:.4f} avg interaction")

print("\n2. STRONGEST SNAP-FEATURE INTERACTIONS:")
top_interactions = snap_results_df.nlargest(5, 'interaction_strength')[
    ['state', 'series_name', 'snap_feature', 'other_feature', 'interaction_strength']
]
for idx, row in top_interactions.iterrows():
    print(f"   - {row['series_name']:12s}: {row['snap_feature']:10s} × {row['other_feature']:20s} = {row['interaction_strength']:.4f}")

print("\n3. SNAP FEATURE IMPORTANCE:")
snap_importance = snap_results_df.groupby('snap_feature')['interaction_strength'].mean().sort_values(ascending=False)
for snap_feat, strength in snap_importance.items():
    print(f"   - {snap_feat:15s}: {strength:.4f} avg interaction")

print("\n" + "="*80)


# %%
# Final visualization: SNAP importance ranking across states
fig, ax = plt.subplots(figsize=(10, 6))

comparison_plot = comparison_df.sort_values('Avg_Interaction_Strength', ascending=True)

bars = ax.barh(comparison_plot['Series_Name'], comparison_plot['Avg_Interaction_Strength'], 
               color=['#e74c3c' if i == 0 else '#3498db' for i in range(len(comparison_plot))])

ax.set_xlabel('Average SNAP-Feature Interaction Strength', fontsize=11)
ax.set_ylabel('State (Food Series)', fontsize=11)
ax.set_title('SNAP Importance Ranking Across States\n(Based on TreeSHAP-IQ Interactions - Food Category)', 
             fontsize=12, fontweight='bold')

# Add value labels
for i, (idx, row) in enumerate(comparison_plot.iterrows()):
    ax.text(row['Avg_Interaction_Strength'] + 0.0005, i, f"{row['Avg_Interaction_Strength']:.4f}", 
            va='center', fontsize=10)

plt.tight_layout()
plt.show()

# Save figure
fig_path = RESULTS_DIR / 'snap_importance_ranking_by_state.png'
fig.savefig(fig_path, dpi=300, bbox_inches='tight')
print(f"✓ Saved SNAP importance ranking to {fig_path}")

print("\n✓ Analysis complete! All results saved to:", RESULTS_DIR)


# %% [markdown]
# ## 9. Local Explanations with TreeSHAP-IQ: High Interaction Examples
#
# Analyze specific instances with high SNAP interactions to understand how the model makes predictions and which features interact most strongly.

# %%
# Find highest interaction instances for each state
print("Identifying instances with highest SNAP interactions...\n")

# Create a mapping of states to their highest interaction instances
high_interaction_instances = {}

for state in TARGET_STATES:  # Updated from TARGET_CATEGORIES to TARGET_STATES
    state_results = snap_results_df[snap_results_df['state'] == state]  # Updated from 'category' to 'state'
    
    # Get top instances by interaction strength
    top_instances = state_results.nlargest(5, 'interaction_strength')
    
    high_interaction_instances[state] = {
        'results': top_instances,
        'forecaster': forecaster,  # Single forecaster for all states
        'X_train': X_train,  # Single X_train for all states
        'feature_order': feature_order,  # Single feature_order for all states
        'state_data': state_food_data[state_food_data['state_id'] == state]  # Filter data for this state
    }
    
    print(f"{state}: Top 5 instances with highest SNAP interactions:")
    for idx, row in top_instances.iterrows():
        print(f"  {row['date'].strftime('%Y-%m-%d')}: {row['snap_feature']} × {row['other_feature'][:15]:15s} = {row['interaction_strength']:.4f}")

print(f"\n✓ Identified high-interaction instances for local explanation analysis")

# %%
high_interaction_instances

# %%
# Generate local explanations for high-interaction instances
print("Generating TreeSHAP-IQ local explanations for high-interaction instances...\n")

local_explanation_results = []
TARGET_STATES =  list(high_interaction_instances.keys())
for category in TARGET_STATES:
    print(f"\n{category}:")
    print("="*70)
    
    cat_results = high_interaction_instances[category]['results']
    forecaster = high_interaction_instances[category]['forecaster']
    X_train = high_interaction_instances[category]['X_train']
    feature_order = high_interaction_instances[category]['feature_order']
    df_cat = high_interaction_instances[category]['state_data']
    
    # Get unique dates from top interactions
    unique_dates = cat_results['date'].unique()
    top_dates = unique_dates[:min(3, len(unique_dates))]  # Top 3 dates or fewer if not available
    
    if len(top_dates) == 0:
        print(f"  (No dates found in results)")
        continue
    
    for date in top_dates:
        print(f"\nDate: {date.strftime('%Y-%m-%d')}")
        
        # Find instance in X_train for this date
        instances_for_date = X_train[X_train.index == date]
        
        if len(instances_for_date) == 0:
            print(f"  (Instance not found in training data)")
            continue
        
        for idx, (inst_date, instance_row) in enumerate(instances_for_date.iterrows()):
            try:
                series_id = instance_row['_level_skforecast']
                
                # Filter for the specific state we are analyzing
                # Ensure we only process the series corresponding to the current 'category' (state)
                target_series_idx = TARGET_STATES.index(category)
                if int(series_id) != target_series_idx:
                    continue

                feature_values = instance_row[feature_order].values.flatten()
                # Get prediction using pre-computed features from X_train
                
                # Make prediction
                pred = forecaster.regressor.predict(feature_values.reshape(1, -1))[0]
                
                # Compute SHAP interactions
                interaction_values:shapiq.InteractionValues = explainer.explain(feature_values)
                interactions_dict = interaction_values.interactions
                
                # Extract key information
                shap_values = interaction_values.baseline_value + interaction_values.values
                
                # Get top contributing features
                if len(interaction_values.values) > 0:
                    top_contrib_indices = np.argsort(np.abs(interaction_values.values))[-5:][::-1]
                    top_contrib_features = [feature_order[i] for i in top_contrib_indices if i < len(feature_order)]
                else:
                    top_contrib_features = []
                
                # Get SNAP-related interactions
                snap_features = ['snap_CA', 'snap_TX', 'snap_WI']
                snap_interactions = {}
                
                for feat_pair, int_val in interactions_dict.items():
                    if len(feat_pair) == 2:
                        if feat_pair[0] < len(feature_order) and feat_pair[1] < len(feature_order):
                            feat1_name = feature_order[feat_pair[0]]
                            feat2_name = feature_order[feat_pair[1]]
                            
                            # Check if involves SNAP
                            if any(snap in feat1_name or snap in feat2_name for snap in snap_features):
                                key = f"{feat1_name} × {feat2_name}"
                                snap_interactions[key] = abs(int_val)
                
                # Get context from category data
                date_matches = df_cat[df_cat['date'] == date]
                date_context = date_matches.iloc[0] if len(date_matches) > 0 else None
                
                # Store results
                local_explanation_results.append({
                    'category': category,
                    'date': date,
                    'state': series_id,
                    'prediction': pred,
                    'base_value': interaction_values.baseline_value,
                    'feature_order': feature_order,
                    'shap_values': interaction_values.values,
                    'interaction_values': interaction_values,
                    'top_features': top_contrib_features,
                    'snap_interactions': snap_interactions,
                    'is_snap_day': date_context['any_snap'] if date_context is not None else False,
                    'is_event_day': date_context['has_event'] if date_context is not None else False,
                    'is_weekend': date_context['is_weekend'] if date_context is not None else False
                })
                
                # Print summary
                print(f"  State {series_id}:")
                print(f"    Prediction: {pred:.2f}")
                print(f"    Base value: {interaction_values.baseline_value:.2f}")
                if date_context is not None:
                    print(f"    Context: SNAP={'Yes' if date_context['any_snap'] else 'No'}, "
                          f"Event={'Yes' if date_context['has_event'] else 'No'}, "
                          f"Weekend={'Yes' if date_context['is_weekend'] else 'No'}")
                print(f"    Top contributing features: {', '.join(top_contrib_features)}")
                
                if snap_interactions:
                    print(f"    Top SNAP interactions:")
                    for interaction_pair in sorted(snap_interactions.items(), key=lambda x: x[1], reverse=True)[:3]:
                        print(f"      - {interaction_pair[0]}: {interaction_pair[1]:.4f}")
            
            except (IndexError, KeyError, ValueError) as e:
                print(f"  Error processing instance: {str(e)}")
                continue

print("\n✓ Local explanations generated for high-interaction instances")

# %%
# Visualize force plots for high-interaction examples
print("Creating force plots for high-interaction instances...\n")

# Select one example from each category with highest interaction
example_explanations = {}
for state in TARGET_STATES:
    top_result = high_interaction_instances[state]['results'].iloc[0]
    
    # Find this instance in local_explanation_results
    found = False
    print(f"Looking for exp: State={state}, Date={top_result['date']}")
    for local_exp in local_explanation_results:
        # Debug first few comparisons if needed
        # print(f"  Checking vs: Cat={local_exp['category']}, Date={local_exp['date']}")
        
        if (local_exp['category'] == state and 
            local_exp['date'] == top_result['date']):
            example_explanations[state] = local_exp
            found = True
            print(f"  Found match!")
            break
    
    if not found:
        print(f"  ❌ No match found for {state} on {top_result['date']}")
        if len(local_explanation_results) > 0:
             print(f"  Available categories: {set(e['category'] for e in local_explanation_results)}")

# Create figure with force plots
fig, axes = plt.subplots(len(TARGET_STATES), 1, figsize=(14, 4 * len(TARGET_STATES)))
if len(TARGET_STATES) == 1:
    axes = [axes]

for idx, state in enumerate(TARGET_STATES):
    if state not in example_explanations:
        continue
    
    exp = example_explanations[state]
    interaction_values = exp['interaction_values']
    date_str = exp['date'].strftime('%Y-%m-%d')
    
    print(f"\n{state} - {date_str}:")
    print(f"  Prediction: {exp['prediction']:.2f}")
    print(f"  Base value: {exp['base_value']:.2f}")
    
    # Create a simple bar plot of SHAP values (force plot equivalent)
    ax = axes[idx]
    
    # Get top contributing features
    feature_contrib = list(zip(exp['feature_order'], exp['shap_values']))
    feature_contrib = sorted(feature_contrib, key=lambda x: abs(x[1]), reverse=True)[:10]
    
    features = [f[0][:20] for f in feature_contrib]
    values = [f[1] for f in feature_contrib]
    colors = ['red' if v < 0 else 'green' for v in values]
    
    ax.barh(features, values, color=colors, alpha=0.7)
    ax.set_xlabel('SHAP Value (contribution to prediction)', fontsize=10)
    ax.set_title(f'{state} - {date_str} | Pred: {exp["prediction"]:.2f} | '
                 f'SNAP: {"✓" if exp["is_snap_day"] else "✗"} | '
                 f'Event: {"✓" if exp["is_event_day"] else "✗"}', fontsize=10)
    ax.axvline(x=0, color='black', linestyle='-', linewidth=0.5)
    ax.grid(axis='x', alpha=0.3)

plt.tight_layout()
plt.show()

# Save figure
fig_path = RESULTS_DIR / 'local_explanations_force_plots.png'
fig.savefig(fig_path, dpi=300, bbox_inches='tight')
print(f"\n✓ Saved force plots to {fig_path}")

# %%
example_explanations
# %%
import numpy as np
from io import BytesIO
from matplotlib import gridspec
import matplotlib.pyplot as plt


# Create network plots showing feature interactions for high-interaction instances
print("\nCreating network plots for feature interactions in high-interaction instances...\n")

print("TARGET_CATEGORIES:", TARGET_CATEGORIES)
# Create subplots for each state
fig, axes = plt.subplots(1, len(TARGET_STATES), figsize=(6*len(TARGET_STATES), 5))
if len(TARGET_STATES) == 1:
    axes = [axes]

figsize = (7, 2.5)

fig = plt.figure(figsize=figsize, dpi=300)
gs = gridspec.GridSpec(1, 3, figure=fig, wspace=0.1, hspace=0.1)
    
for idx, state in enumerate(TARGET_STATES):
    if state not in example_explanations:
        continue
    
    exp = example_explanations[state]
    interaction_values = exp['interaction_values']
    date_str = exp['date'].strftime('%Y-%m-%d')
    feature_order = exp['feature_order']
    
    # Create a subplot in the grid
    ax = fig.add_subplot(gs[0, idx])
        
    print("Generating network plot for", state, "...")
    print("Interaction values:", interaction_values)
    print("Feature order:", feature_order)
    # Generate network plot off-screen
    print(f"\nProcessing {state}...")
    
    # Check interaction values
    max_val = 0
    if hasattr(interaction_values, 'values'):
        vals = interaction_values.values
        if len(vals) > 0:
            max_val = np.max(np.abs(vals))
    
    print(f"  Max interaction value: {max_val:.6f}")
    
    if max_val < 1e-6:
        print("  ⚠ Interaction values too small, plot may be empty.")
    
    # Create plot with validation
    try:
        temp_fig, _ = shapiq.plot.network_plot(
            interaction_values, 
            feature_names=feature_order, 
            show=False
        )
        
        # Save to buffer - Simplified parameters to avoid clipping/invisibility
        buf = BytesIO()
        temp_fig.savefig(buf, format="png", dpi=150)
        buf.seek(0)
        img = plt.imread(buf, format="png")
        
        ax.imshow(img)
        ax.axis('off')
        
        buf.close()
        plt.close(temp_fig)
        print("  ✓ Network plot generated")
        
    except Exception as e:
        print(f"  ❌ Error creating plot: {e}")
        ax.text(0.5, 0.5, f"Plot Error:\n{str(e)}", ha='center', va='center')
    

# plt.tight_layout()
# plt.show()


# Save figure
fig_path = RESULTS_DIR / 'local_explanations_network_plots.png'
# fig.savefig(fig_path, dpi=300, bbox_inches='tight')

plt.tight_layout()
# save as high-res image if needed
plt.savefig(fig_path, dpi=600)
plt.show()
print(f"✓ Saved network plots to {fig_path}")

# %%
print(type(local_explanation_results))
local_explanation_results

# %%
        # Create a network plot for each state with max Snap x level interaction
print("\nGenerating aggregated interaction network plot...")
df = pd.DataFrame(local_explanation_results)
if local_explanation_results:
    for state in TARGET_STATES:
        #find the highest snap x level interaction for the state in local_explanation_results
        #create dataframe of local_explanation_results
        # print(df.head())
        df_state = df[df['category'] == state]
        interaction_values =   df_state["snap_interactions"]
        inter_df=pd.DataFrame(interaction_values.tolist())
        # print(inter_df)

        # find the row index with the maximum value
        max_row_index = inter_df[f"_level_skforecast × snap_{state}"].idxmax()
        date = df_state.iloc[max_row_index]['date']
        print(date)
        interactions = df_state.iloc[max_row_index]['interaction_values']
        temp_fig, _ = shapiq.plot.network_plot(
            interactions,
            feature_names=feature_order,
            show=False
        )

        # Save to buffer - Simplified parameters to avoid clipping/invisibility
        from io import BytesIO
        buf = BytesIO()
        temp_fig.savefig(buf, format="png", dpi=600)
        buf.seek(0)
        img = plt.imread(buf, format="png")

        fig, ax = plt.subplots()
        ax.imshow(img)
        ax.axis('off')
        buf.close()
        # plt.title(f"SNAP x Level Interaction for {state} on {date.strftime('%Y-%m-%d')}", loc='center', fontsize=12)
        plt.savefig(f"{RESULTS_DIR}/{state}_snap_level_interaction2.pdf", dpi=600)
        plt.close(temp_fig)
        plt.show()
       


# %%

# %%
######################################################
# Create the networks for 2013-04-08
#########################################################

print("\nGenerating networks for 2013-04-08")

# calculate again the interactions for 2013-04-08
date = '2013-04-08'

print(X_train.loc[date])   
# print(high_interaction_instances)
   
for i in range(len(X_train.loc[date])):
    exp = explainer.explain(X_train.loc[date].iloc[i])
    fig, ax = shapiq.plot.network_plot(
            exp,
            feature_names=feature_order,
            show=False,
            # figsize=(10, 10)
        )
    # map level_skforecast to name series name

    state_id = X_train.loc[date].iloc[i]['_level_skforecast']
    state_name = forecaster.series_names_in_[int(state_id)]
    plt.title(f"Second order interaction for {state_name} on {date}", fontsize=12)
    plt.show()


# %%
######################################################
# Explain all snap days for WI and aggregate interactions
#########################################################

import numpy as np

wi_id =  list(forecaster.series_names_in_).index('FOOD_WI')
wi_snap_data = X_train[(X_train['_level_skforecast'] == wi_id) & (X_train['snap_WI'] == 1)]

idx_snap = list(feature_order).index('snap_WI')
idx_level = list(feature_order).index('_level_skforecast')

wi_interactions = []

temp_sample = wi_snap_data.sample(frac=0.1)

for i in tqdm(range(len(temp_sample))):
    exp = explainer.explain(temp_sample.iloc[i])
    wi_interactions.append(exp[(idx_snap, idx_level)])

wi_interactions = np.array(wi_interactions)

print(f"Mean Absolute Interaction: {np.mean(np.abs(wi_interactions)):.4f}")
print(f"Min Interaction: {np.min(wi_interactions):.4f}")
print(f"Max Interaction: {np.max(wi_interactions):.4f}")
print(f"Positive Interactions: {np.sum(wi_interactions > 0)} / {len(wi_interactions)}")






 

# %%
# Compare local explanations: SNAP days vs Regular days
print("Comparing SHAP explanations between SNAP days and regular days...\n")

comparison_summary = {
    'snap_days': {'predictions': [], 'snap_contributions': [], 'interaction_strengths': []},
    'regular_days': {'predictions': [], 'snap_contributions': [], 'interaction_strengths': []}
}

for state in TARGET_STATES:  # Updated from TARGET_CATEGORIES to TARGET_STATES
    state_results = snap_results_df[snap_results_df['state'] == state]  # Updated from 'category' to 'state'
    df_state = state_food_data[state_food_data['state_id'] == state]  # Updated from category_data to state_food_data filtered
    # Use single forecaster, X_train, feature_order, explainer for all states
    
    print(f"\n{state}:")
    print("-" * 70)
    
    # Sample instances
    snap_dates = df_state[df_state['any_snap'] == 1]['date'].unique()  # Updated from df_cat to df_state
    regular_dates = df_state[df_state['any_snap'] == 0]['date'].unique()  # Updated from df_cat to df_state
    
    # Get random samples
    snap_sample = np.random.choice(snap_dates, size=min(5, len(snap_dates)), replace=False)
    regular_sample = np.random.choice(regular_dates, size=min(5, len(regular_dates)), replace=False)
    
    # Analyze SNAP days
    print("SNAP Days:")
    for date in snap_sample:
        date = pd.Timestamp(date)
        instances = X_train[X_train.index == date]
        if len(instances) == 0:
            continue
        
        for inst_date, inst_row in instances.iterrows():
            feature_values = inst_row[feature_order].values.flatten()
            pred = forecaster.regressor.predict(feature_values.reshape(1, -1))[0]  # Use single forecaster
            
            interaction_values = explainer.explain(feature_values)  # Use single explainer
            interactions_dict = interaction_values.interactions
            
            # Count SNAP interactions
            snap_interaction_count = 0
            for feat_pair, strength in interactions_dict.items():
                if len(feat_pair) == 2:
                    feat1 = feature_order[feat_pair[0]]
                    feat2 = feature_order[feat_pair[1]]
                    if any('snap' in f.lower() for f in [feat1, feat2]):
                        snap_interaction_count += abs(strength)
            
            comparison_summary['snap_days']['predictions'].append(pred)
            comparison_summary['snap_days']['interaction_strengths'].append(snap_interaction_count)
            
            print(f"  {date.strftime('%Y-%m-%d')}: Pred={pred:.2f}, "
                  f"SNAP Interactions={snap_interaction_count:.4f}")
    # Analyze regular days
    print("\nRegular Days (no SNAP):")
    for date in regular_sample:
        date = pd.Timestamp(date)
        instances = X_train[X_train.index == date]
        if len(instances) == 0:
            continue
        
        for inst_date, inst_row in instances.iterrows():
            feature_values = inst_row[feature_order].values.flatten()
            pred = forecaster.regressor.predict(feature_values.reshape(1, -1))[0]  # Use single forecaster
            
            interaction_values = explainer.explain(feature_values)  # Use single explainer
            interactions_dict = interaction_values.interactions
            
            # Count SNAP interactions
            snap_interaction_count = 0
            for feat_pair, strength in interactions_dict.items():
                if len(feat_pair) == 2:
                    feat1 = feature_order[feat_pair[0]]
                    feat2 = feature_order[feat_pair[1]]
                    if any('snap' in f.lower() for f in [feat1, feat2]):
                        snap_interaction_count += abs(strength)
            
            comparison_summary['regular_days']['predictions'].append(pred)
            comparison_summary['regular_days']['interaction_strengths'].append(snap_interaction_count)
            
            print(f"  {date.strftime('%Y-%m-%d')}: Pred={pred:.2f}, "
                  f"SNAP Interactions={snap_interaction_count:.4f}")
             

print("\n" + "="*70)
print("SUMMARY STATISTICS: SNAP DAYS vs REGULAR DAYS")
print("="*70)

print(f"\nSNAP Days:")
print(f"  Average Prediction: {np.mean(comparison_summary['snap_days']['predictions']):.2f}")
print(f"  Average SNAP Interaction Strength: {np.mean(comparison_summary['snap_days']['interaction_strengths']):.4f}")
print(f"  Std Dev SNAP Interactions: {np.std(comparison_summary['snap_days']['interaction_strengths']):.4f}")

print(f"\nRegular Days:")
print(f"  Average Prediction: {np.mean(comparison_summary['regular_days']['predictions']):.2f}")
print(f"  Average SNAP Interaction Strength: {np.mean(comparison_summary['regular_days']['interaction_strengths']):.4f}")
print(f"  Std Dev SNAP Interactions: {np.std(comparison_summary['regular_days']['interaction_strengths']):.4f}")

print(f"\nDifference (SNAP - Regular):")
pred_diff = np.mean(comparison_summary['snap_days']['predictions']) - np.mean(comparison_summary['regular_days']['predictions'])
interact_diff = (np.mean(comparison_summary['snap_days']['interaction_strengths']) - 
                 np.mean(comparison_summary['regular_days']['interaction_strengths']))
print(f"  Prediction Difference: {pred_diff:.2f}")
print(f"  SNAP Interaction Difference: {interact_diff:.4f}")
print("="*70)

# %%
# Visualize prediction comparison: SNAP days vs Regular days
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Box plot of predictions
axes[0].boxplot([comparison_summary['snap_days']['predictions'], 
                 comparison_summary['regular_days']['predictions']], 
                labels=['SNAP Days', 'Regular Days'])
axes[0].set_ylabel('Prediction Value')
axes[0].set_title('Sales Predictions: SNAP Days vs Regular Days')
axes[0].grid(axis='y', alpha=0.3)

# Box plot of SNAP interactions
axes[1].boxplot([comparison_summary['snap_days']['interaction_strengths'], 
                 comparison_summary['regular_days']['interaction_strengths']], 
                labels=['SNAP Days', 'Regular Days'])
axes[1].set_ylabel('SNAP Interaction Strength')
axes[1].set_title('SNAP Feature Interactions: SNAP Days vs Regular Days')
axes[1].grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.show()

# Save figure
fig_path = RESULTS_DIR / 'local_explanations_snap_comparison.png'
fig.savefig(fig_path, dpi=300, bbox_inches='tight')
print(f"✓ Saved SNAP days comparison plot to {fig_path}")

# %%
# Export detailed local explanation results
print("\nExporting local explanation analysis results...\n")

# Create detailed explanation summary
local_exp_summary = []

for exp in local_explanation_results:
    local_exp_summary.append({
        'category': exp['category'],
        'date': exp['date'],
        'state': exp['state'],
        'prediction': exp['prediction'],
        'base_value': exp['base_value'],
        'is_snap_day': exp['is_snap_day'],
        'is_event_day': exp['is_event_day'],
        'is_weekend': exp['is_weekend'],
        'top_feature_1': exp['top_features'][0] if len(exp['top_features']) > 0 else None,
        'top_feature_2': exp['top_features'][1] if len(exp['top_features']) > 1 else None,
        'top_feature_3': exp['top_features'][2] if len(exp['top_features']) > 2 else None,
        'num_snap_interactions': len(exp['snap_interactions']),
        'max_snap_interaction_strength': max(exp['snap_interactions'].values()) if exp['snap_interactions'] else 0
    })

local_exp_df = pd.DataFrame(local_exp_summary)

# Save to CSV
local_exp_export_path = RESULTS_DIR / 'local_explanations_summary.csv'
local_exp_df.to_csv(local_exp_export_path, index=False)
print(f"✓ Saved local explanation summaries to {local_exp_export_path}")

# Print sample
print("\nSample Local Explanations:")
print("="*90)
print(local_exp_df.head(10).to_string(index=False))
print("="*90)

# Statistics
print("\n\nLOCAL EXPLANATION STATISTICS")
print("="*70)

print("\nBy Category:")
category_stats = local_exp_df.groupby('category').agg({
    'prediction': ['mean', 'std', 'min', 'max'],
    'num_snap_interactions': 'mean',
    'max_snap_interaction_strength': 'mean'
}).round(4)
print(category_stats)

print("\n\nBy Day Type:")
snap_stats = local_exp_df.groupby('is_snap_day').agg({
    'prediction': ['mean', 'std'],
    'num_snap_interactions': 'mean',
    'max_snap_interaction_strength': 'mean'
}).round(4)
snap_stats.index = ['Not SNAP Day', 'SNAP Day']
print(snap_stats)

event_stats = local_exp_df.groupby('is_event_day').agg({
    'prediction': ['mean', 'std'],
    'num_snap_interactions': 'mean',
    'max_snap_interaction_strength': 'mean'
}).round(4)
event_stats.index = ['No Event', 'Event Day']
print(event_stats)

# %%
# Create comprehensive local explanation report
print("\n\n" + "="*70)
print("COMPREHENSIVE LOCAL EXPLANATION REPORT")
print("="*70)

report_text = f"""
LOCAL EXPLANATION ANALYSIS: TreeSHAP-IQ High Interaction Instances
{'-'*70}

1. HIGHEST INTERACTION INSTANCES ANALYZED
   - Total instances explained: {len(local_exp_df)}
   - Categories covered: {', '.join(local_exp_df['category'].unique())}
   - Date range: {local_exp_df['date'].min()} to {local_exp_df['date'].max()}

2. PREDICTION PATTERNS
   - Average prediction (all): {local_exp_df['prediction'].mean():.2f}
   - Average prediction (SNAP days): {local_exp_df[local_exp_df['is_snap_day']]['prediction'].mean():.2f}
   - Average prediction (Regular days): {local_exp_df[~local_exp_df['is_snap_day']]['prediction'].mean():.2f}
   - Average prediction (Event days): {local_exp_df[local_exp_df['is_event_day']]['prediction'].mean():.2f}

3. SNAP INTERACTION FINDINGS
   - Avg SNAP interactions per instance: {local_exp_df['num_snap_interactions'].mean():.2f}
   - Max SNAP interactions per instance: {local_exp_df['num_snap_interactions'].max():.0f}
   - Average max interaction strength: {local_exp_df['max_snap_interaction_strength'].mean():.4f}
   
4. INSTANCES WITH STRONG SNAP INTERACTIONS
   - Instances with SNAP interactions: {(local_exp_df['num_snap_interactions'] > 0).sum()} out of {len(local_exp_df)}
   - Percentage: {(local_exp_df['num_snap_interactions'] > 0).sum() / len(local_exp_df) * 100:.1f}%

5. MOST COMMON INTERACTING FEATURE PAIRS
   - Analyzing top contributing features across all high-interaction instances
"""

print(report_text)

# Find most common feature interactions from all local explanations
all_snap_interactions = []
for exp in local_explanation_results:
    for interaction_pair in exp['snap_interactions'].keys():
        all_snap_interactions.append(interaction_pair)

from collections import Counter
interaction_counter = Counter(all_snap_interactions)

print("   Top 10 SNAP Feature Interactions (by frequency):")
for interaction, count in interaction_counter.most_common(10):
    pct = count / len(local_explanation_results) * 100
    print(f"   - {interaction:45s}: {count:3d} times ({pct:5.1f}%)")

print(f"\n{'-'*70}")
print("✓ Local explanation analysis complete!")
print(f"{'='*70}")

# %% [markdown]
# ## 10. SNAP Effects by State and Month Analysis
#
# Analyze how SNAP days impact sales predictions across different states and months for food categories.


# %% [markdown]
# ## 11. Network Plots for Each State on Respective SNAP Days
#
# Generate network plots showing feature interactions on SNAP days for each state.


# %%
# Generate network plots for each state on a SNAP day
print("Generating network plots for each state on respective SNAP days...\n")

# Find a SNAP day for each state
state_snap_instances = {}

for state, series_name in zip(TARGET_STATES, STATE_SERIES_NAMES):
    print(f"\n{series_name}:")
    print("="*70)
    
    df_state = state_food_data[state_food_data['state_id'] == state]
    
    # Find SNAP days for this state
    snap_col = f'snap_{state}'
    snap_dates = df_state[df_state[snap_col] == 1]['date'].unique()
    
    if len(snap_dates) == 0:
        print(f"  No SNAP days found for {state}")
        continue
    
    # Pick the first SNAP day with highest interaction strength from our results
    state_results = snap_results_df[snap_results_df['state'] == state]
    if len(state_results) > 0:
        snap_date_selected = state_results.nlargest(1, 'interaction_strength')['date'].iloc[0]
    else:
        snap_date_selected = snap_dates[0]
    
    # Find instance in X_train for this date and state
    instances_for_date = X_train[X_train.index == snap_date_selected]
    
    if len(instances_for_date) == 0:
        print(f"  No training instance found for {snap_date_selected.strftime('%Y-%m-%d')}")
        continue
    
    # Find the instance for this specific state
    for idx, (inst_date, inst_row) in enumerate(instances_for_date.iterrows()):
        inst_series_id = inst_row['_level_skforecast']
        
        if inst_series_id == series_name:
            print(f"  SNAP Date: {snap_date_selected.strftime('%Y-%m-%d')}")
            
            # Make prediction
            feature_values = inst_row[feature_order].values.flatten()
            pred = forecaster.regressor.predict(feature_values.reshape(1, -1))[0]
            
            # Compute SHAP interactions
            interaction_values = explainer.explain(feature_values)
            
            # Store for visualization
            state_snap_instances[state] = {
                'series_name': series_name,
                'date': snap_date_selected,
                'prediction': pred,
                'feature_values': feature_values,
                'interaction_values': interaction_values,
                'base_value': interaction_values.baseline_value
            }
            
            print(f"  Prediction: {pred:.2f}")
            print(f"  Base value: {interaction_values.baseline_value:.2f}")
            break

print(f"\n✓ Identified SNAP day instances for network visualization")

# Create network plots for each state
print("\n\nCreating network plots...")

fig = plt.figure(figsize=(18, 5))
gs = gridspec.GridSpec(1, 3, figure=fig, wspace=0.25)

for idx, (state, series_name) in enumerate(zip(TARGET_STATES, STATE_SERIES_NAMES)):
    if state not in state_snap_instances:
        continue
    
    instance_data = state_snap_instances[state]
    interaction_values = instance_data['interaction_values']
    date_str = instance_data['date'].strftime('%Y-%m-%d')
    
    ax = fig.add_subplot(gs[0, idx])
    
    try:
        # Create network plot using shapiq
        temp_fig = shapiq.plot.network_plot(
            interaction_values, 
            feature_names=feature_order,
            show=False
        )
        
        # Copy axes content
        temp_ax = temp_fig.axes[0]
        for artist in temp_ax.get_children():
            ax.add_artist(artist)
        
        plt.close(temp_fig)
        
        ax.set_title(f'{series_name}\nSNAP Day: {date_str}\nPred: {instance_data["prediction"]:.2f}', 
                     fontsize=11, fontweight='bold')
        
    except Exception as e:
        print(f"  Warning creating network plot for {series_name}: {str(e)}")
        ax.text(0.5, 0.5, f'Network plot\nfor {series_name}', 
                ha='center', va='center', transform=ax.transAxes)

plt.tight_layout()
plt.show()

# Save figure
fig_path = RESULTS_DIR / 'state_snap_network_plots.png'
fig.savefig(fig_path, dpi=300, bbox_inches='tight')
print(f"\n✓ Saved state SNAP network plots to {fig_path}")


# %%
# Analyze SNAP day effects by state and month
print("Analyzing SNAP effects by state and month for food categories...\n")

snap_state_month_analysis = []

for state in TARGET_STATES:  # Changed from TARGET_CATEGORIES to TARGET_STATES
    print(f"\n{state}:")
    print("="*70)
    
    df_state = state_food_data[state_food_data['state_id'] == state]  # Changed from category_data[category] to state_food_data filtered
    # Use single forecaster, X_train, feature_order, explainer
    
    # Group by month, and SNAP day status
    df_state['month'] = pd.to_datetime(df_state['date']).dt.month
    df_state['month_name'] = pd.to_datetime(df_state['date']).dt.strftime('%B')
    
    # Analyze predictions and SNAP interactions by month
    for month in sorted(df_state['month'].unique()):
        month_data = df_state[df_state['month'] == month]
        month_name = month_data['month_name'].iloc[0]
        
        # Separate SNAP and non-SNAP days
        snap_days = month_data[month_data['any_snap'] == 1]
        regular_days = month_data[month_data['any_snap'] == 0]
        
        snap_preds = []
        snap_snap_interactions = []
        regular_preds = []
        regular_snap_interactions = []
        
        # Analyze SNAP days
        for date in snap_days['date'].unique():
            instances = X_train[X_train.index == date]  # Use single X_train
            if len(instances) == 0:
                continue
            
            for idx, (inst_date, inst_row) in enumerate(instances.iterrows()):
                try:
                    feature_values = inst_row[feature_order].values.flatten()  # Use single feature_order
                    pred = forecaster.regressor.predict(feature_values.reshape(1, -1))[0]  # Use single forecaster
                    
                    interaction_values = explainer.explain(feature_values)  # Use single explainer
                    interactions_dict = interaction_values.interactions
                    
                    # Count SNAP interactions
                    snap_interaction_count = 0
                    for feat_pair, strength in interactions_dict.items():
                        if len(feat_pair) == 2:
                            feat1 = feature_order[feat_pair[0]]
                            feat2 = feature_order[feat_pair[1]]
                            if any('snap' in f.lower() for f in [feat1, feat2]):
                                snap_interaction_count += abs(strength)
                    
                    snap_preds.append(pred)
                    snap_snap_interactions.append(snap_interaction_count)
                except Exception as e:
                    continue
        
        # Analyze regular days
        for date in regular_days['date'].unique():
            instances = X_train[X_train.index == date]  # Use single X_train
            if len(instances) == 0:
                continue
            
            for idx, (inst_date, inst_row) in enumerate(instances.iterrows()):
                try:
                    feature_values = inst_row[feature_order].values.flatten()  # Use single feature_order
                    pred = forecaster.regressor.predict(feature_values.reshape(1, -1))[0]  # Use single forecaster
                    
                    interaction_values = explainer.explain(feature_values)  # Use single explainer
                    interactions_dict = interaction_values.interactions
                    
                    # Count SNAP interactions
                    snap_interaction_count = 0
                    for feat_pair, strength in interactions_dict.items():
                        if len(feat_pair) == 2:
                            feat1 = feature_order[feat_pair[0]]
                            feat2 = feature_order[feat_pair[1]]
                            if any('snap' in f.lower() for f in [feat1, feat2]):
                                snap_interaction_count += abs(strength)
                    
                    regular_preds.append(pred)
                    regular_snap_interactions.append(snap_interaction_count)
                except Exception as e:
                    continue
        
        # Store results
        if snap_preds and regular_preds:
            snap_state_month_analysis.append({
                'state': state,
                'month': month,
                'month_name': month_name,
                'snap_avg_pred': np.mean(snap_preds),
                'regular_avg_pred': np.mean(regular_preds),
                'snap_avg_interaction': np.mean(snap_snap_interactions),
                'regular_avg_interaction': np.mean(regular_snap_interactions),
                'pred_diff': np.mean(snap_preds) - np.mean(regular_preds),
                'interaction_diff': np.mean(snap_snap_interactions) - np.mean(regular_snap_interactions)
            })
            
            print(f"  {month_name}: SNAP pred={np.mean(snap_preds):.2f}, Regular pred={np.mean(regular_preds):.2f}, "
                  f"Diff={np.mean(snap_preds) - np.mean(regular_preds):.2f}")
            print(f"           SNAP interact={np.mean(snap_snap_interactions):.4f}, Regular interact={np.mean(regular_snap_interactions):.4f}, "
                  f"Diff={np.mean(snap_snap_interactions) - np.mean(regular_snap_interactions):.4f}")

# Create summary DataFrame
if snap_state_month_analysis:
    snap_month_df = pd.DataFrame(snap_state_month_analysis)
    print(f"\n✓ Completed monthly SNAP analysis for {len(snap_month_df)} state-month combinations")
    
    # Save to CSV
    csv_path = RESULTS_DIR / 'snap_state_month_analysis.csv'
    snap_month_df.to_csv(csv_path, index=False)
    print(f"✓ Saved results to {csv_path}")
else:
    print("\n⚠ No monthly analysis data collected")
