"""
Unit tests for prediction_analysis module.
"""

import pytest
import pandas as pd
import numpy as np
from src import prediction_analysis


class TestRestructurePredictionsByProduct:
    """Tests for restructure_predictions_by_product function."""

    def test_basic_restructuring(self):
        """Test basic prediction restructuring."""
        pred_df = pd.DataFrame({
            "level": ["prod_a", "prod_b", "prod_a", "prod_b"],
            "pred": [1.0, 2.0, 1.5, 2.5],
        })

        result = prediction_analysis.restructure_predictions_by_product(
            pred_df
        )

        assert "prod_a" in result
        assert "prod_b" in result
        assert np.allclose(result["prod_a"], [1.0, 1.5])
        assert np.allclose(result["prod_b"], [2.0, 2.5])

    def test_missing_column(self):
        """Test with missing required column."""
        pred_df = pd.DataFrame({
            "level": ["a", "b"],
            # Missing 'pred' column
        })

        with pytest.raises(KeyError, match="Missing required columns"):
            prediction_analysis.restructure_predictions_by_product(pred_df)

    def test_custom_level_col(self):
        """Test with custom level column name."""
        pred_df = pd.DataFrame({
            "product": ["prod_a", "prod_b"],
            "pred": [1.0, 2.0],
        })

        result = prediction_analysis.restructure_predictions_by_product(
            pred_df, level_col="product"
        )

        assert "prod_a" in result


class TestComputeErrorMetrics:
    """Tests for compute_error_metrics function."""

    def test_perfect_predictions(self):
        """Test with perfect predictions."""
        y_true = np.array([1.0, 2.0, 3.0])
        y_pred = np.array([1.0, 2.0, 3.0])

        result = prediction_analysis.compute_error_metrics(y_true, y_pred)

        assert result["mae"] == 0.0
        assert result["rmse"] == 0.0
        assert result["mape"] == 0.0

    def test_known_errors(self):
        """Test with known errors."""
        y_true = np.array([1.0, 2.0, 3.0])
        y_pred = np.array([1.1, 2.1, 3.1])

        result = prediction_analysis.compute_error_metrics(y_true, y_pred)

        # All errors are 0.1, MAE = 0.1
        assert np.isclose(result["mae"], 0.1, atol=0.001)
        assert result["rmse"] > 0
        assert result["mape"] > 0

    def test_shape_mismatch(self):
        """Test with mismatched shapes."""
        y_true = np.array([1.0, 2.0])
        y_pred = np.array([1.0, 2.0, 3.0])

        with pytest.raises(ValueError, match="Shape mismatch"):
            prediction_analysis.compute_error_metrics(y_true, y_pred)


class TestComputeErrorByScenario:
    """Tests for compute_error_by_scenario function."""

    def test_basic_scenario(self):
        """Test basic scenario error computation."""
        y_true = np.array([1.0, 2.0, 3.0, 4.0])
        y_pred = np.array([1.1, 2.1, 3.1, 4.1])
        mask = np.array([True, False, True, False])

        result = prediction_analysis.compute_error_by_scenario(
            y_true, y_pred, mask
        )

        assert np.isclose(result["mae"], 0.1)
        assert "rmse" in result
        assert "mape" in result

    def test_empty_scenario(self):
        """Test with empty scenario."""
        y_true = np.array([1.0, 2.0])
        y_pred = np.array([1.1, 2.1])
        mask = np.array([False, False])

        with pytest.raises(ValueError, match="No instances"):
            prediction_analysis.compute_error_by_scenario(y_true, y_pred, mask)


class TestComputeMetricsByScenario:
    """Tests for compute_metrics_by_scenario function."""

    def test_basic_multi_scenario(self):
        """Test basic multi-scenario metrics."""
        test_data = pd.DataFrame({
            "product_a": [1.0, 2.0, 3.0, 4.0],
            "promo": [0, 1, 0, 1],
        })

        preds = {"product_a": np.array([1.1, 2.1, 3.1, 4.1])}

        scenarios = {
            "promo": test_data["promo"] > 0,
            "no_promo": test_data["promo"] == 0,
        }

        result = prediction_analysis.compute_metrics_by_scenario(
            test_data, preds, ["product_a"], scenarios
        )

        assert "product_a" in result
        assert "promo" in result["product_a"]
        assert "no_promo" in result["product_a"]

    def test_default_scenario(self):
        """Test with default 'all' scenario."""
        test_data = pd.DataFrame({
            "product_a": [1.0, 2.0, 3.0],
        })

        preds = {"product_a": np.array([1.1, 2.1, 3.1])}

        result = prediction_analysis.compute_metrics_by_scenario(
            test_data, preds, ["product_a"]
        )

        assert "all" in result["product_a"]

    def test_missing_product(self):
        """Test with missing product in predictions."""
        test_data = pd.DataFrame({
            "product_a": [1.0, 2.0, 3.0],
            "product_b": [4.0, 5.0, 6.0],
        })

        preds = {"product_a": np.array([1.1, 2.1, 3.1])}
        # product_b not in predictions

        result = prediction_analysis.compute_metrics_by_scenario(
            test_data, preds, ["product_a", "product_b"]
        )

        assert "product_a" in result
        assert "product_b" not in result


class TestGetWorstPredictions:
    """Tests for get_worst_predictions function."""

    def test_basic_worst(self):
        """Test getting worst predictions."""
        y_true = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        y_pred = np.array([1.1, 4.0, 3.2, 3.5, 5.5])

        indices, errors = prediction_analysis.get_worst_predictions(
            y_true, y_pred, top_n=2
        )

        assert len(indices) == 2
        assert len(errors) == 2
        assert 1 in indices  # Worst error at index 1 (2.0 vs 4.0)

    def test_top_n_exceeds_length(self):
        """Test when top_n exceeds array length."""
        y_true = np.array([1.0, 2.0])
        y_pred = np.array([1.1, 2.1])

        indices, errors = prediction_analysis.get_worst_predictions(
            y_true, y_pred, top_n=5
        )

        assert len(indices) == 2  # Only 2 samples available
