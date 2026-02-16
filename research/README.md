# Reproducible SHAPIQ Analysis Research Pipeline

This directory contains a structured 3-notebook pipeline for training forecasting models and computing SHAPIQ explanations with MLflow experiment tracking.

## Quick Start

### 1. Run Notebooks in Order

Execute the notebooks sequentially:

```bash
# Notebook 1: Prepare data and train model
jupyter notebook notebooks/01_data_and_training.ipynb

# Notebook 2: Compute SHAPIQ explanations
jupyter notebook notebooks/02_explanations.ipynb

# Notebook 3: Analyze results and create visualizations
jupyter notebook notebooks/03_analysis.ipynb
```

### 2. View Experiments

After running all notebooks, view MLflow experiments:

```bash
mlflow ui --backend-store-uri ./mlruns
```

Then visit `http://localhost:5000` to see all experiments, metrics, and artifacts.

## Directory Structure

```
research/
├── notebooks/
│   ├── 01_data_and_training.ipynb    # Load data, train model, log to MLflow
│   ├── 02_explanations.ipynb         # Compute SHAPIQ explanations, save artifacts
│   └── 03_analysis.ipynb             # Analyze results, create visualizations
├── outputs/
│   ├── models/                       # Trained model artifacts
│   │   └── forecaster.pkl            # LightGBM forecaster
│   ├── artifacts/                    # Analysis artifacts
│   │   ├── explanations.pkl          # SHAPIQ explainer & interaction values
│   │   └── interaction_summary.csv   # Feature interaction statistics
│   ├── figures/                      # Publication-quality visualizations
│   │   ├── top_interactions.png
│   │   └── ...
│   └── data/                         # Processed datasets
├── config.py                         # Shared configuration (modify this!)
├── mlruns/                           # MLflow tracking database (auto-created)
└── README.md                         # This file
```

## Notebook Overview

### 01: Data Preparation & Model Training

**Purpose**: Load data, prepare train/test split, train LightGBM model

**Key Steps**:
1. Load synthetic competitive products dataset
2. Split: last 365 days for testing
3. Train `ForecasterRecursiveMultiSeries` with LightGBM
4. Log experiment parameters and model to MLflow

**Outputs**:
- `outputs/models/forecaster.pkl` - Trained model
- MLflow run with parameters and model artifact

**Time**: ~2-5 minutes

---

### 02: SHAPIQ Explanations & Interaction Analysis

**Purpose**: Compute Shapley interaction values for features

**Key Steps**:
1. Load trained model
2. Prepare training data matrices
3. Initialize SHAPIQ TreeExplainer (max_order=2)
4. Compute interactions for sample of instances
5. Save explainer and results

**Outputs**:
- `outputs/artifacts/explanations.pkl` - Explainer + interaction values
- MLflow run with configuration and artifact

**Time**: ~3-10 minutes (depends on sample size)

---

### 03: Analysis & Results

**Purpose**: Analyze interaction patterns and create visualizations

**Key Steps**:
1. Load computed explanations
2. Calculate global interaction importance
3. Create visualization (top interactions)
4. Generate statistical summary
5. Log metrics and figures to MLflow

**Outputs**:
- `outputs/figures/top_interactions.png` - Visualization
- `outputs/artifacts/interaction_summary.csv` - Statistics
- MLflow run with metrics and artifacts

**Time**: ~1-2 minutes

## Configuration

Edit `config.py` to modify:

| Parameter | Purpose | Current Value |
|-----------|---------|---------------|
| `DATA_CONFIG['source_path']` | Dataset location | `../data/synthetic/...` |
| `DATA_CONFIG['test_size_days']` | Test set size | 365 |
| `MODEL_CONFIG['lags']` | Autoregressive lags | [1, 2, 7] |
| `MODEL_CONFIG['n_estimators']` | LightGBM trees | 300 |
| `SHAPIQ_CONFIG['max_order']` | Interaction order | 2 |
| `SHAPIQ_CONFIG['sample_size']` | Instances to explain | 500 |

All changes take effect immediately in new notebook runs.

## Dataset Information

**Source**: `../data/synthetic/competitive_products_dataset_with_control_saturday.csv`

**Structure**:
- **Date range**: Synthetic time series with ~1000+ days
- **Products**: 
  - `product_a_demand` - Product with promotions
  - `product_b_demand` - Product with promotions
  - `product_c_demand` - Control product (no promotions)
- **Features**:
  - `promo_a` - Binary promotion for Product A
  - `promo_b` - Binary promotion for Product B
  - `weekend` - Binary weekend indicator

**Size**: ~1400 rows × 6 columns

## MLflow Experiment Tracking

All experiments are logged to **local MLflow storage** at `research/mlruns/`.

### View Experiments

```bash
mlflow ui --backend-store-uri ./mlruns
```

### Logged Information

Each notebook logs:

**Notebook 1 (Training)**:
- Parameters: lags, n_estimators, train/test sizes
- Artifacts: Trained model (forecaster.pkl)

**Notebook 2 (Explanations)**:
- Parameters: max_order, explainer type, sample size
- Artifacts: Explainer + interaction values (explanations.pkl)

**Notebook 3 (Analysis)**:
- Metrics: n_instances, n_features, mean interaction magnitude
- Artifacts: Figures, summary CSV

## Reproducibility

The pipeline is designed for full reproducibility:

✅ **Fixed random seeds**: All operations use `random_state=23`  
✅ **Configuration-driven**: No hardcoded values in notebooks  
✅ **Data versioning**: Dataset path in config  
✅ **Model versioning**: MLflow artifacts and config  
✅ **Experiment tracking**: All runs logged to MLflow  
✅ **Documentation**: README + inline comments  

To reproduce results:
1. Edit `config.py` if needed
2. Run all three notebooks in order
3. Results will be identical (same random seed)

## Output Artifacts

### models/
- **forecaster.pkl** - Trained LightGBM forecaster object

### artifacts/
- **explanations.pkl** - Pickled dictionary with:
  - `explainer`: SHAPIQ TreeExplainer instance
  - `interaction_values`: Array of interaction values
  - `feature_names`: List of feature names
  - `sample_indices`: Indices of explained instances
- **interaction_summary.csv** - CSV with:
  - Feature names
  - Mean absolute interaction values
  - Interaction value standard deviations

### figures/
- **top_interactions.png** - Bar plot of top 10 feature interactions
- (Additional visualizations can be added)

### data/
- (Processed datasets if saved by analysis notebook)

## Extending the Pipeline

### Add a New Model

Edit `config.py`:
```python
MODEL_CONFIG = {
    "regressor_type": "XGBRegressor",  # Change this
    "regressor_params": {...},
}
```

### Change SHAPIQ Settings

Edit `config.py`:
```python
SHAPIQ_CONFIG = {
    "max_order": 3,  # Compute 3-way interactions
    "sample_size": 1000,  # Explain more instances
}
```

### Add Custom Visualizations

Add cells to notebook 3 (analysis):
```python
# Create custom plot
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(10, 6))
# ... your visualization code ...
fig.savefig(FIGURES_DIR / 'custom_plot.png', dpi=300)
mlflow.log_artifact(str(FIGURES_DIR / 'custom_plot.png'))
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Dataset not found | Check `config.py` data path matches actual file location |
| MLflow UI not working | Run `pip install mlflow>=2.10.0` and restart |
| Notebook 2 slow | Reduce `SHAPIQ_CONFIG['sample_size']` in config.py |
| Out of memory | Reduce sample size or use fewer instances |
| Results differ between runs | Verify `random_state=23` is set (for reproducibility) |

## Dependencies

Required packages (all in `pyproject.toml`):
- pandas, numpy
- scikit-learn, lightgbm
- shapiq
- skforecast
- mlflow
- jupyter, ipykernel
- plotly, matplotlib, seaborn

Install all: `uv pip install -r requirements.txt`

## Next Steps

1. ✅ Run `01_data_and_training.ipynb` - trains model
2. ✅ Run `02_explanations.ipynb` - computes explanations
3. ✅ Run `03_analysis.ipynb` - analyzes results
4. ✅ Run `mlflow ui --backend-store-uri ./mlruns` - view experiments
5. 📊 Modify `config.py` and rerun for new experiments
6. 📝 Extend analysis notebooks with custom visualizations

## Contact & Questions

For issues or questions about the pipeline:
1. Check the README (this file)
2. Review inline notebook comments
3. Examine `config.py` for parameter descriptions
4. Check MLflow UI for experiment logs
