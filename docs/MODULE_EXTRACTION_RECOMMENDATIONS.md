# Module Extraction Recommendations

## Overview
This document outlines recommended functions to extract from the notebook into separate reusable modules. Organizing code into modules will improve:
- **Reusability**: Use functions across multiple notebooks and scripts
- **Testability**: Unit test individual functions independently
- **Maintainability**: Centralize logic and reduce duplication
- **Clarity**: Keep notebooks focused on analysis, not implementation

---

## Proposed Module Structure

```
shap_interaction/
├── src/
│   ├── __init__.py
│   ├── data_processing.py          # Data loading & preprocessing
│   ├── model_training.py           # Model initialization & fitting
│   ├── prediction_analysis.py      # Prediction & error analysis
│   ├── explainability.py           # SHAP-IQ explanation utilities
│   ├── fidelity_metrics.py         # Fidelity evaluation metrics
│   └── visualization.py            # Plotting & visualization functions
├── notebooks/
│   └── interaction_fidelity_analysis.ipynb
└── tests/
    ├── test_data_processing.py
    ├── test_model_training.py
    └── test_fidelity_metrics.py
```

---

## Module 1: `data_processing.py`

**Purpose**: Handle data loading, splitting, and feature engineering

### Functions to Extract:

#### `create_promo_features(df, column_name)`
```python
def create_promo_features(df, column_name):
    """Flag transition: 1 if promo ON today but OFF yesterday"""
```
- **Usage**: One-time feature creation
- **Reusability**: High (can apply to any promotion column)
- **Test cases**: Different column patterns, edge cases

#### `prepare_train_test_split(data, train_ratio=0.8)`
```python
def prepare_train_test_split(data, split_day_count=365):
    """Split data into train/test sets by day count"""
```
- **Usage**: Required for all experiments
- **Reusability**: Very High
- **Parameters**: Configurable split point

---

## Module 2: `model_training.py`

**Purpose**: Model creation, fitting, and configuration

### Functions to Extract:

#### `create_forecaster(regressor_params=None, lags=None, transformer_series=None)`
```python
def create_forecaster(
    regressor=None,
    lags=[1, 2, 7],
    transformer_series=StandardScaler(),
    transformer_exog=None,
    encoding='ordinal'
):
    """Create a configured ForecasterRecursiveMultiSeries instance"""
```
- **Usage**: Consistent model initialization
- **Reusability**: Very High
- **Parameters**: All hyperparameters configurable
- **Returns**: Trained forecaster object

#### `fit_forecaster(forecaster, train_data, target_cols, exog_cols, random_state=23)`
```python
def fit_forecaster(forecaster, train_data, target_cols, exog_cols):
    """Train the forecaster and return fitted model"""
```
- **Usage**: Standardized training pipeline
- **Reusability**: High

---

## Module 3: `prediction_analysis.py`

**Purpose**: Generate predictions and analyze forecast errors

### Functions to Extract:

#### `generate_predictions(forecaster, test_data, exog_cols, target_cols)`
```python
def generate_predictions(forecaster, test_data, exog_cols, target_cols):
    """Generate multi-series predictions and restructure into dict"""
```
- **Returns**: Dict of predictions by product
- **Reusability**: Very High

#### `compute_scenario_metrics(test_data, predictions_dict, target_cols, scenarios=None)`
```python
def compute_scenario_metrics(test_data, predictions_dict, target_cols):
    """
    Compute MAE and other metrics for different promotion scenarios
    
    Returns:
        dict: {product: {scenario: metrics}}
    """
```
- **Parameters**: Customizable scenario definitions
- **Returns**: Comprehensive metric dictionary

#### `compute_error_by_scenario(y_true, y_pred, scenario_mask)`
```python
def compute_error_by_scenario(y_true, y_pred, scenario_mask):
    """Compute MAE for a specific scenario"""
```
- **Reusability**: Very High
- **Flexibility**: Works with any scenario mask

---

## Module 4: `explainability.py`

**Purpose**: SHAP-IQ initialization and explanation utilities

### Functions to Extract:

#### `initialize_shapiq_explainer(model, max_order=2)`
```python
def initialize_shapiq_explainer(model, max_order=2):
    """Initialize TreeExplainer with configured parameters"""
```
- **Reusability**: Very High
- **Flexibility**: Configurable order

#### `extract_feature_order(X_data, exclude_cols=['_level_skforecast'])`
```python
def extract_feature_order(X_data, exclude_cols=['_level_skforecast']):
    """Extract feature names in order, optionally excluding columns"""
```
- **Reusability**: Very High
- **Handles**: DataFrame column extraction

#### `create_series_id_mappings(X_train, target_cols)`
```python
def create_series_id_mappings(X_train, target_cols):
    """
    Create mappings between series IDs and human-readable names
    
    Returns:
        dict: {series_id: series_name}
        list: unique_series_ids
    """
```
- **Reusability**: High
- **Purpose**: Consistent series naming

#### `explain_instance(explainer, X_train, instance_idx, feature_names)`
```python
def explain_instance(explainer, instance_data):
    """
    Explain a single instance and return interaction values
    
    Handles:
        - Feature ordering
        - Error handling for edge cases
    """
```
- **Reusability**: Very High
- **Safety**: Includes error handling

---

## Module 5: `fidelity_metrics.py`

**Purpose**: Calculate explanation fidelity metrics

### Functions to Extract:

#### `calculate_sign_agreement(shap_iq_values, ground_truth_interactions)`
```python
def calculate_sign_agreement(shap_iq_values, ground_truth_interactions):
    """
    Compare sign of SHAP-IQ interactions vs Ground Truth
    
    Returns:
        float: Proportion where sign(SHAP) == sign(GT)
    """
```
- **Reusability**: **VERY HIGH** - Core metric
- **Documentation**: Already documented
- **Tests**: Easy to unit test

#### `extract_interaction_value(interaction_values, feature1, feature2, feature_list)`
```python
def extract_interaction_value(interaction_values, feature1, feature2, feature_list):
    """Extract specific interaction value from SHAP-IQ results"""
```
- **Reusability**: High
- **Safety**: Robust error handling

#### `compute_fpr_on_control(shap_values, ground_truth, control_mask, threshold=0.01)`
```python
def compute_fpr_on_control(shap_values, ground_truth, control_mask, threshold):
    """
    Compute False Positive Rate on control series
    
    FPR = # significant interactions detected on control / total control interactions
    """
```
- **Reusability**: High
- **Purpose**: Measure spurious interaction detection

#### `compute_sign_agreement_across_instances(explainer, X_data, feature_indices, ground_truth)`
```python
def compute_sign_agreement_across_instances(
    explainer, 
    X_data, 
    feature_indices, 
    ground_truth,
    sample_size=50
):
    """
    Compute sign agreement metric across multiple instances
    
    Returns:
        dict: {
            'sign_agreement': float,
            'num_instances': int,
            'mean_shap_value': float,
            'interaction_values': array
        }
    """
```
- **Reusability**: Very High
- **Efficiency**: Sampling for large datasets

---

## Module 6: `visualization.py`

**Purpose**: Plotting and visualization functions

### Functions to Extract:

#### `plot_scenario_analysis(test_data, predictions_dict, target_cols, scenarios=None)`
```python
def plot_scenario_analysis(test_data, predictions_dict, target_cols):
    """
    Create 2x3 grid showing MAE by scenario
    
    Returns: matplotlib figure
    """
```
- **Reusability**: High
- **Customization**: Configurable scenarios

#### `plot_predictions_vs_actual(test_data, predictions_dict, target_cols, exog_cols)`
```python
def plot_predictions_vs_actual(test_data, predictions_dict, target_cols, exog_cols):
    """Create interactive Plotly visualization with promo overlays"""
```
- **Reusability**: Very High
- **Interactive**: Uses Plotly

#### `plot_sign_agreement_results(sign_agreement_results, shap_values, ground_truth)`
```python
def plot_sign_agreement_results(sign_agreement_results, shap_values, ground_truth):
    """
    Visualize sign agreement metric with histograms and bar charts
    
    Returns: matplotlib figure
    """
```
- **Reusability**: High
- **Information**: Shows distribution + agreement score

#### `plot_network_with_values(interaction_values, feature_names, instance_features)`
```python
def plot_network_with_values(interaction_values, feature_names, instance_features):
    """
    Plot SHAP-IQ network with feature values as annotations
    
    Returns: matplotlib figure with annotations
    """
```
- **Reusability**: Very High
- **Enhancement**: Adds feature values to plot

---

## Module 7: `widgets.py` (Optional - for interactive components)

**Purpose**: iPywidgets UI components for notebooks

### Functions to Extract:

#### `create_instance_filter_widgets(X_train, dates)`
```python
def create_instance_filter_widgets(X_train, dates):
    """
    Create and return configured filter widgets
    
    Returns: {
        'search_box': Text widget,
        'promo_a_filter': Dropdown,
        'promo_b_filter': Dropdown,
        'weekend_filter': Dropdown,
        'series_filter': Dropdown,
        'instance_selector': Dropdown
    }
    """
```
- **Reusability**: High
- **Purpose**: Consistent UI across notebooks

#### `create_threshold_slider()`
```python
def create_threshold_slider(min_val=0.0, max_val=0.1, step=0.01):
    """Create contribution threshold FloatSlider"""
```
- **Simplicity**: Minimal configuration needed

#### `update_instance_options(widgets_dict, X_train, dates)`
```python
def update_instance_options(search_value, promo_a, promo_b, weekend, series):
    """Update instance selector based on filter values"""
```
- **Reusability**: High
- **Purpose**: Encapsulate filter logic

---

## Migration Plan

### Phase 1: Core Utilities (Low Risk)
1. ✅ `fidelity_metrics.py` - Self-contained, easy to test
2. ✅ `data_processing.py` - Simple feature engineering
3. ✅ `explainability.py` - SHAP utilities

### Phase 2: Model & Prediction (Medium Risk)
1. `model_training.py` - Depends on skforecast API
2. `prediction_analysis.py` - Uses forecaster output

### Phase 3: Visualization (Low Risk)
1. `visualization.py` - Pure plotting, no dependencies on state
2. `widgets.py` - Optional UI components

### Phase 4: Integration
1. Update notebook to import from modules
2. Add unit tests for each module
3. Document module usage

---

## Example: Refactored Notebook Structure

```python
# At top of notebook
from src.data_processing import prepare_train_test_split
from src.model_training import create_forecaster, fit_forecaster
from src.prediction_analysis import generate_predictions, compute_scenario_metrics
from src.explainability import initialize_shapiq_explainer, create_series_id_mappings
from src.fidelity_metrics import calculate_sign_agreement
from src.visualization import plot_scenario_analysis, plot_sign_agreement_results

# Notebook becomes clean and focused:
# 1. Load data
train_data, test_data = prepare_train_test_split(data)

# 2. Train model
forecaster = create_forecaster()
fit_forecaster(forecaster, train_data, target_cols, exog_cols)

# 3. Generate predictions
predictions_dict = generate_predictions(forecaster, test_data, exog_cols, target_cols)

# 4. Compute metrics
scenario_metrics = compute_scenario_metrics(test_data, predictions_dict, target_cols)

# 5. Create visualizations
plot_scenario_analysis(test_data, predictions_dict, target_cols)

# 6. Calculate fidelity
sign_agreement = calculate_sign_agreement(shap_values, ground_truth)
```

---

## Priority by Impact

### 🔴 HIGH PRIORITY (Use immediately)
- `fidelity_metrics.py` - Core analysis functions
- `explainability.py` - Reused for multiple products
- `visualization.py` - Called multiple times in notebook

### 🟡 MEDIUM PRIORITY (Extract soon)
- `model_training.py` - Needed for reproducibility
- `prediction_analysis.py` - Supports multiple workflows

### 🟢 LOW PRIORITY (Extract later)
- `data_processing.py` - One-time use but useful for consistency
- `widgets.py` - Optional enhancement

---

## Testing Strategy

Each module should have corresponding tests:

```python
# tests/test_fidelity_metrics.py
def test_calculate_sign_agreement():
    """Test sign agreement with known inputs"""
    shap_vals = np.array([-0.12, 0.05, -0.08])
    gt_vals = np.array([-0.15, 0.0, -0.20])
    result = calculate_sign_agreement(shap_vals, gt_vals)
    assert result == 2/2  # 2 out of 2 agreements

def test_calculate_sign_agreement_no_gt():
    """Test with no ground truth interactions"""
    shap_vals = np.array([0.1, 0.2])
    gt_vals = np.array([0, 0])
    result = calculate_sign_agreement(shap_vals, gt_vals)
    assert np.isnan(result)
```

---

## Next Steps

1. **Create module skeleton**: Set up `src/` directory structure
2. **Extract Phase 1 functions**: Start with fidelity metrics
3. **Add docstrings & type hints**: Use standard format
4. **Write unit tests**: Test each function independently
5. **Update notebook**: Import and use extracted modules
6. **Document usage**: Add README for each module

