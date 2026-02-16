"""
Configuration for reproducible SHAPIQ analysis research pipeline.

This module centralizes all configuration parameters used across the three notebooks.
Modify values here to experiment with different settings without touching notebook code.
"""
from pathlib import Path

# ============================================================================
# Directory Configuration
# ============================================================================

RESEARCH_DIR = Path(__file__).parent
OUTPUTS_DIR = RESEARCH_DIR / "outputs"
MODELS_DIR = OUTPUTS_DIR / "models"
ARTIFACTS_DIR = OUTPUTS_DIR / "artifacts"
FIGURES_DIR = OUTPUTS_DIR / "figures"
DATA_DIR = OUTPUTS_DIR / "data"
RANDOM_STATE = 23

# Auto-create output directories
for directory in [MODELS_DIR, ARTIFACTS_DIR, FIGURES_DIR, DATA_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# ============================================================================
# Data Configuration
# ============================================================================

DATA_CONFIG = {
    # "source_path": Path(__file__).parent.parent / "data" / "synthetic" /  "competitive_products_dataset_with_control_saturday.csv",
    "source_path": r"E:\repos\shap_interaction\data\synthetic\competitive_products_dataset_with_ground_truth_multipliers.csv",
    "test_size_days": 365,
    "random_state": 23,
}

# ============================================================================
# Feature Configuration
# ============================================================================

TARGET_SERIES = [
    "product_a_demand",
    "product_b_demand",
    "product_c_demand",
]

EXOG_FEATURES = [
    "promo_a",
    "promo_b",
    "weekend",
]

# ============================================================================
# Model Configuration
# ============================================================================

MODEL_CONFIG = {
    "regressor_type": "LGBMRegressor",
    "regressor_params": {
        "random_state": RANDOM_STATE,
        "verbose": -1,
        "n_estimators": 500,
    },
    "lags": [1, 2, 7],
    "encoding": "ordinal",
}

# ============================================================================
# SHAPIQ Configuration
# ============================================================================

SHAPIQ_CONFIG = {
    "max_order": 2,
    "explainer_type": "TreeExplainer",
    "sample_size": 500,  # Number of instances to explain
    "random_state": RANDOM_STATE
}

# ============================================================================
# MLflow Configuration
# ============================================================================

MLFLOW_CONFIG = {
    "tracking_uri": str(RESEARCH_DIR / "mlruns"),
    "experiment_name": "competitive_products_analysis",
}
