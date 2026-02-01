"""
Unit tests for fidelity_metrics module.
"""

import pytest
import numpy as np
import pandas as pd
from src import fidelity_metrics


class TestCalculateSignAgreement:
    """Tests for calculate_sign_agreement function."""

    def test_perfect_agreement(self):
        """Test with perfect sign agreement."""
        shap = np.array([-0.12, -0.08, -0.15])
        gt = np.array([-0.15, -0.20, -0.10])
        result = fidelity_metrics.calculate_sign_agreement(shap, gt)
        assert result == 1.0

    def test_no_agreement(self):
        """Test with no sign agreement."""
        shap = np.array([0.12, 0.08, 0.15])
        gt = np.array([-0.15, -0.20, -0.10])
        result = fidelity_metrics.calculate_sign_agreement(shap, gt)
        assert result == 0.0

    def test_partial_agreement(self):
        """Test with partial agreement."""
        shap = np.array([-0.12, 0.05, -0.08])
        gt = np.array([-0.15, 0.0, -0.20])
        result = fidelity_metrics.calculate_sign_agreement(shap, gt)
        # Only 2 non-zero GT values, both agree
        assert result == 1.0

    def test_no_ground_truth(self):
        """Test with no non-zero ground truth values."""
        shap = np.array([0.1, 0.2, 0.3])
        gt = np.array([0.0, 0.0, 0.0])
        result = fidelity_metrics.calculate_sign_agreement(shap, gt)
        assert np.isnan(result)

    def test_shape_mismatch(self):
        """Test with mismatched shapes."""
        shap = np.array([0.1, 0.2])
        gt = np.array([0.0, 0.0, 0.0])
        with pytest.raises(ValueError, match="Shape mismatch"):
            fidelity_metrics.calculate_sign_agreement(shap, gt)

    def test_list_input(self):
        """Test with list inputs."""
        shap = [-0.12, -0.08]
        gt = [-0.15, -0.10]
        result = fidelity_metrics.calculate_sign_agreement(shap, gt)
        assert result == 1.0


class TestExtractInteractionValue:
    """Tests for extract_interaction_value function."""

    def test_extract_from_values_attribute(self):
        """Test extracting value from interactions.values."""

        class MockInteractionValues:
            def __init__(self):
                self.values = np.array(
                    [[1.0, -0.5, 0.2], [-0.5, 2.0, -0.1], [0.2, -0.1, 1.5]]
                )

        iv = MockInteractionValues()
        features = ["promo_a", "promo_b", "weekend"]

        result = fidelity_metrics.extract_interaction_value(
            iv, "promo_a", "promo_b", features
        )

        assert result == -0.5

    def test_feature_not_found(self):
        """Test with feature not in list."""

        class MockInteractionValues:
            def __init__(self):
                self.values = np.array([[1.0, -0.5], [-0.5, 2.0]])

        iv = MockInteractionValues()
        features = ["promo_a", "promo_b"]

        with pytest.raises(ValueError, match="Feature not found"):
            fidelity_metrics.extract_interaction_value(
                iv, "promo_c", "promo_b", features
            )

    def test_no_values_attribute(self):
        """Test object without values attribute."""

        class MockInteractionValues:
            pass

        iv = MockInteractionValues()
        features = ["promo_a", "promo_b"]

        result = fidelity_metrics.extract_interaction_value(
            iv, "promo_a", "promo_b", features
        )

        assert result == 0.0


class TestComputeMagnitudeAgreement:
    """Tests for compute_magnitude_agreement function."""

    def test_within_tolerance(self):
        """Test values within tolerance."""
        shap = np.array([-0.14, -0.16])
        gt = np.array([-0.15, -0.15])
        result = fidelity_metrics.compute_magnitude_agreement(
            shap, gt, tolerance=0.1
        )
        assert result == 1.0

    def test_outside_tolerance(self):
        """Test values outside tolerance."""
        shap = np.array([-0.05, -0.30])
        gt = np.array([-0.15, -0.15])
        result = fidelity_metrics.compute_magnitude_agreement(
            shap, gt, tolerance=0.1
        )
        assert result == 0.0

    def test_partial_tolerance(self):
        """Test partial tolerance agreement."""
        shap = np.array([-0.14, -0.30])
        gt = np.array([-0.15, -0.15])
        result = fidelity_metrics.compute_magnitude_agreement(
            shap, gt, tolerance=0.1
        )
        assert result == 0.5


class TestComputeFalsePositiveRate:
    """Tests for compute_false_positive_rate function."""

    def test_no_false_positives(self):
        """Test with no false positives."""
        shap = np.array([0.001, 0.002, 0.005])
        control_mask = np.array([True, True, True])
        result = fidelity_metrics.compute_false_positive_rate(
            shap, control_mask, threshold=0.01
        )
        assert result == 0.0

    def test_all_false_positives(self):
        """Test with all false positives."""
        shap = np.array([0.05, 0.08, 0.15])
        control_mask = np.array([True, True, True])
        result = fidelity_metrics.compute_false_positive_rate(
            shap, control_mask, threshold=0.01
        )
        assert result == 1.0

    def test_partial_false_positives(self):
        """Test with partial false positives."""
        shap = np.array([0.001, 0.002, 0.15, 0.005])
        control_mask = np.array([True, True, True, True])
        result = fidelity_metrics.compute_false_positive_rate(
            shap, control_mask, threshold=0.01
        )
        assert result == 0.25

    def test_no_control_instances(self):
        """Test with no control instances."""
        shap = np.array([0.001, 0.002])
        control_mask = np.array([False, False])
        result = fidelity_metrics.compute_false_positive_rate(
            shap, control_mask, threshold=0.01
        )
        assert np.isnan(result)


class TestInterpretSignAgreement:
    """Tests for interpret_sign_agreement function."""

    def test_excellent(self):
        """Test excellent interpretation."""
        result = fidelity_metrics.interpret_sign_agreement(0.85)
        assert "EXCELLENT" in result

    def test_good(self):
        """Test good interpretation."""
        result = fidelity_metrics.interpret_sign_agreement(0.75)
        assert "GOOD" in result

    def test_fair(self):
        """Test fair interpretation."""
        result = fidelity_metrics.interpret_sign_agreement(0.55)
        assert "FAIR" in result

    def test_poor(self):
        """Test poor interpretation."""
        result = fidelity_metrics.interpret_sign_agreement(0.40)
        assert "POOR" in result

    def test_nan(self):
        """Test NaN interpretation."""
        result = fidelity_metrics.interpret_sign_agreement(np.nan)
        assert "NO DATA" in result
