"""
Test configuration and fixtures.

Provides shared test utilities and fixtures for pytest.
"""

import pytest
import numpy as np
import pandas as pd


@pytest.fixture
def sample_arrays():
    """Sample numpy arrays for testing."""
    return {
        "shap_vals": np.array([-0.12, 0.05, -0.08]),
        "gt_vals": np.array([-0.15, 0.0, -0.20]),
        "control_vals": np.array([0.001, 0.002, 0.15, 0.005]),
    }


@pytest.fixture
def sample_dataframe():
    """Sample pandas DataFrame for testing."""
    np.random.seed(42)
    dates = pd.date_range("2023-01-01", periods=100)
    return pd.DataFrame(
        {
            "promo_a": np.random.randint(0, 2, 100),
            "promo_b": np.random.randint(0, 2, 100),
            "weekend": np.random.randint(0, 2, 100),
            "product_a": np.random.uniform(10, 100, 100),
            "product_b": np.random.uniform(10, 100, 100),
            "_level_skforecast": np.repeat([0, 1], 50),
        },
        index=dates,
    )


@pytest.fixture
def sample_predictions():
    """Sample predictions dictionary."""
    return {
        "product_a": np.array(
            [
                11.2,
                15.3,
                18.5,
                22.1,
                25.3,
                28.9,
                32.1,
                35.4,
                38.7,
                42.1,
            ]
        ),
        "product_b": np.array(
            [
                21.1,
                24.5,
                28.3,
                31.9,
                35.2,
                38.8,
                42.3,
                45.7,
                49.1,
                52.5,
            ]
        ),
    }
