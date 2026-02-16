# Quick Start Guide

## Setup (One-Time)

```bash
# Navigate to research directory
cd research

# Ensure dependencies installed
pip install mlflow>=2.10.0
```

## Run Pipeline

### Step 1: Train Model
```bash
jupyter notebook notebooks/01_data_and_training.ipynb
# Run all cells (Ctrl+A, Shift+Enter)
```

### Step 2: Compute Explanations
```bash
jupyter notebook notebooks/02_explanations.ipynb
# Run all cells (Ctrl+A, Shift+Enter)
```

### Step 3: Analyze Results
```bash
jupyter notebook notebooks/03_analysis.ipynb
# Run all cells (Ctrl+A, Shift+Enter)
```

## View Results

### MLflow UI
```bash
mlflow ui --backend-store-uri ./mlruns
# Opens http://localhost:5000
```

### Output Files
```
outputs/
├── models/
│   └── forecaster.pkl          ← Trained model
├── artifacts/
│   ├── explanations.pkl        ← SHAPIQ results
│   └── interaction_summary.csv ← Feature statistics
├── figures/
│   ├── top_interactions.png
│   └── interaction_distribution.png
└── data/
    └── (processed datasets)
```

## Customize Experiments

Edit `config.py`:

```python
# Change dataset
DATA_CONFIG['source_path'] = 'path/to/your/dataset.csv'

# Change model hyperparameters
MODEL_CONFIG['regressor_params']['n_estimators'] = 500

# Change SHAPIQ settings
SHAPIQ_CONFIG['max_order'] = 3
SHAPIQ_CONFIG['sample_size'] = 1000

# Change output directories
# (auto-created relative to config.py)
```

Then rerun all three notebooks to compare results.

## Troubleshooting

| Error | Solution |
|-------|----------|
| `FileNotFoundError` for dataset | Check `config.py` path matches actual file |
| MLflow UI not accessible | Run `pip install --upgrade mlflow` |
| Notebook 2 is slow | Reduce `sample_size` in `config.py` |
| Memory error | Reduce `sample_size` or model `n_estimators` |
| Results differ between runs | Verify `random_state=23` in config |

## Key Files

| File | Purpose |
|------|---------|
| `config.py` | 📝 Shared configuration (modify here!) |
| `01_data_and_training.ipynb` | 🔄 Train model |
| `02_explanations.ipynb` | 🔬 Compute SHAPIQ |
| `03_analysis.ipynb` | 📊 Analyze results |
| `README.md` | 📚 Full documentation |
| `mlruns/` | 📈 MLflow tracking database |

## Common Tasks

### Experiment with Different Hyperparameters
```python
# In config.py, change:
MODEL_CONFIG['regressor_params']['n_estimators'] = 500
MODEL_CONFIG['lags'] = [1, 7, 14]

# Then run notebooks 01, 02, 03 again
# Compare results in MLflow UI
```

### Increase Explanation Sample Size
```python
# In config.py, change:
SHAPIQ_CONFIG['sample_size'] = 1000  # More instances to explain
```

### Compute 3-Way Interactions
```python
# In config.py, change:
SHAPIQ_CONFIG['max_order'] = 3  # Instead of 2
```

## Performance Tips

- **Fast**: `max_order=2`, `sample_size=500` (default)
- **Balanced**: `max_order=2`, `sample_size=1000`
- **Thorough**: `max_order=3`, `sample_size=1000` (slower)

---

**Ready to start?** Open `notebooks/01_data_and_training.ipynb` and run all cells!
