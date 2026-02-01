"""
SHAP Interaction Analysis Package

Core modules for interaction fidelity analysis:
- fidelity_metrics: Calculate explanation fidelity metrics
- explainability: SHAP-IQ explanation utilities
- prediction_analysis: Forecast prediction analysis
- data_processing: Data loading and preprocessing
- visualization: Plotting and visualization functions
"""

from . import (
    fidelity_metrics,
    explainability,
    prediction_analysis,
    data_processing,
    visualization,
)

__version__ = "0.1.0"
__all__ = [
    "fidelity_metrics",
    "explainability",
    "prediction_analysis",
    "data_processing",
    "visualization",
]
