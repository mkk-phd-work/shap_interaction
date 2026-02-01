# Quick Start Guide

## Installation

1. Navigate to the workspace root:
```bash
cd e:\repos\shap_interaction
```

2. Install the package in development mode:
```bash
pip install -e .
```

3. Run tests to verify everything works:
```bash
pytest tests/ -v
```

## Import Examples

```python
# Import entire modules
from src import fidelity_metrics, explainability, prediction_analysis
from src import data_processing, visualization

# Or import specific functions
from src.fidelity_metrics import calculate_sign_agreement, interpret_sign_agreement
from src.data_processing import split_train_test_by_days, create_promo_features
from src.visualization import create_scenario_color_map
```

## Common Workflows

### 1. Data Preparation

```python
from src import data_processing
import pandas as pd

# Load data
df = pd.read_csv('data.csv')

# Create promotion features
df['promo_start'] = data_processing.create_promo_features(df, 'promotion')

# Split into train/test
train_df, test_df = data_processing.split_train_test_by_days(df, train_days=300)

# Validate required columns
data_processing.validate_required_columns(df, ['product_a', 'product_b'])
```

### 2. SHAP Explanation

```python
from src import explainability

# Extract feature names
features = explainability.extract_feature_order(
    train_df, 
    exclude_cols=['_level_skforecast']
)

# Get feature indices for a specific pair
feature_indices, feature_names = explainability.get_feature_indices(
    features, 
    ['product_a', 'product_b']
)

# Prepare an instance for explanation
instance_data, instance_values = explainability.prepare_instance_for_explanation(
    train_df, 
    instance_idx=42, 
    feature_names=features
)
```

### 3. Evaluate Explanation Quality

```python
from src import fidelity_metrics
import numpy as np

# Create ground truth interactions (example)
ground_truth = np.array([
    -0.15,  # Product A & B interaction (cannibalization)
    -0.15,  # Product B & C interaction  
    0.0     # Product A & C interaction
])

# Calculate agreement
shap_values = np.array([-0.12, -0.18, 0.02])  # From SHAP-IQ explainer
agreement_score = fidelity_metrics.calculate_sign_agreement(
    shap_values, 
    ground_truth
)

# Interpret result
quality = fidelity_metrics.interpret_sign_agreement(agreement_score)
print(f"Explanation Quality: {quality}")  # Output: "GOOD" or "FAIR" etc.
```

### 4. Analyze Predictions

```python
from src import prediction_analysis
import numpy as np

y_true = test_df['sales']
y_pred = model.predict(test_df)

# Compute overall metrics
metrics = prediction_analysis.compute_error_metrics(y_true, y_pred)
print(f"MAE: {metrics['mae']:.4f}")
print(f"RMSE: {metrics['rmse']:.4f}")
print(f"MAPE: {metrics['mape']:.2f}%")

# Get worst predictions
worst_actual, worst_pred = prediction_analysis.get_worst_predictions(
    y_true, 
    y_pred, 
    top_n=10
)
```

### 5. Scenario-Based Analysis

```python
from src import prediction_analysis
import numpy as np

# Define scenarios (e.g., promo vs no-promo)
scenarios = {
    'with_promotion': test_df['promo'] == 1,
    'without_promotion': test_df['promo'] == 0,
}

# Compute metrics by scenario
scenario_metrics = prediction_analysis.compute_metrics_by_scenario(
    test_df=test_df,
    predictions_dict={'product_a': y_pred},
    target_cols=['sales'],
    scenarios=scenarios
)

# Access results
print(scenario_metrics['product_a']['with_promotion'])
```

### 6. Visualization Helpers

```python
from src import visualization
import matplotlib.pyplot as plt

# Create color scheme for scenarios
colors = visualization.create_scenario_color_map([
    'with_promotion',
    'without_promotion'
])

# Format metrics for display
metrics = {'mae': 0.123456, 'rmse': 0.234567}
formatted = visualization.format_metric_for_display(metrics, decimals=3)
print(formatted)

# Create summary table
summary = visualization.create_metric_summary_table(
    {
        'scenario_1': {'mae': 0.1, 'rmse': 0.15},
        'scenario_2': {'mae': 0.12, 'rmse': 0.18},
    },
    decimals=2
)
print(summary)
```

## Testing

### Run All Tests
```bash
pytest tests/ -v
```

### Run Specific Test Module
```bash
pytest tests/test_fidelity_metrics.py -v
```

### Run Specific Test Class
```bash
pytest tests/test_fidelity_metrics.py::TestCalculateSignAgreement -v
```

### Run Specific Test
```bash
pytest tests/test_fidelity_metrics.py::TestCalculateSignAgreement::test_perfect_agreement -v
```

### Generate Coverage Report
```bash
pytest tests/ --cov=src --cov-report=html
```

## API Reference

See [MODULE_STRUCTURE.md](MODULE_STRUCTURE.md) for detailed function signatures.

### Quick Function Lookup

**Data Processing:**
- `create_promo_features()` - Transition detection
- `split_train_test_by_days()` - Temporal splitting
- `validate_required_columns()` - Data validation

**Explainability:**
- `extract_feature_order()` - Get feature names
- `prepare_instance_for_explanation()` - Format instance for SHAP
- `validate_explainer_features()` - Check feature compatibility

**Fidelity Metrics:**
- `calculate_sign_agreement()` - Main quality metric
- `interpret_sign_agreement()` - Convert to readable format
- `compute_magnitude_agreement()` - Magnitude-based metric

**Prediction Analysis:**
- `compute_error_metrics()` - MAE/RMSE/MAPE
- `compute_metrics_by_scenario()` - Scenario-based analysis
- `restructure_predictions_by_product()` - Organize predictions

**Visualization:**
- `create_scenario_color_map()` - Color scheme
- `format_metric_for_display()` - Readable output
- `annotate_bar_values()` - Label bar charts

## Troubleshooting

### Import Errors
If you get `ModuleNotFoundError: No module named 'src'`, ensure:
1. You're in the workspace root directory
2. The `src/` directory exists with `__init__.py`
3. You've run `pip install -e .` in development mode

### Type Annotation Errors
The code uses `numpy.typing` which requires:
- NumPy >= 1.20
- Python >= 3.9 (recommended)

For older Python versions, comments like `# type: ignore` may be needed.

### Test Failures
Common causes:
1. **Feature order mismatch** - Ensure trained feature names match data columns
2. **Shape mismatches** - Check array dimensions match function requirements
3. **Missing values** - NaN handling varies by function; see docstrings

## Contributing

When adding new functions:
1. Add to appropriate module in `src/`
2. Include full type annotations
3. Write docstring with Args, Returns, Raises, Examples
4. Create corresponding tests in `tests/`
5. Run `pytest tests/ -v` to verify

## Support

For questions about specific functions, see their docstrings:

```python
from src.fidelity_metrics import calculate_sign_agreement
help(calculate_sign_agreement)
```

This displays full documentation including usage examples.
