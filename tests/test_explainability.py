"""
Unit tests for explainability module.
"""

import pytest
import pandas as pd
import numpy as np
from src import explainability


class TestExtractFeatureOrder:
    """Tests for extract_feature_order function."""

    def test_basic_extraction(self, sample_dataframe):
        """Test basic feature extraction."""
        result = explainability.extract_feature_order(sample_dataframe)
        assert isinstance(result, list)
        assert "_level_skforecast" not in result

    def test_custom_exclusion(self, sample_dataframe):
        """Test custom column exclusion."""
        result = explainability.extract_feature_order(
            sample_dataframe, exclude_cols=["promo_a", "_level_skforecast"]
        )
        assert "promo_a" not in result
        assert "_level_skforecast" not in result
        assert "promo_b" in result

    def test_empty_dataframe(self):
        """Test with empty dataframe."""
        df = pd.DataFrame()
        result = explainability.extract_feature_order(df)
        assert result == []


class TestGetFeatureIndices:
    """Tests for get_feature_indices function."""

    def test_exact_match(self):
        """Test exact feature matching."""
        features = ["promo_a", "promo_b", "weekend"]
        indices, found = explainability.get_feature_indices(
            features, ["promo_a", "promo_b"]
        )
        assert indices == [0, 1]
        assert found == ["promo_a", "promo_b"]

    def test_partial_match(self):
        """Test partial feature matching."""
        features = ["lag_1_promo_a", "lag_1_promo_b", "weekend"]
        indices, found = explainability.get_feature_indices(
            features, ["promo_a"]
        )
        assert indices == [0]
        assert "lag_1_promo_a" in found

    def test_feature_not_found(self):
        """Test with features not found."""
        features = ["a", "b", "c"]
        with pytest.raises(ValueError, match="None of"):
            explainability.get_feature_indices(features, ["x", "y"])


class TestCreateSeriesIdMappings:
    """Tests for create_series_id_mappings function."""

    def test_basic_mapping(self):
        """Test basic series ID mapping."""
        df = pd.DataFrame({
            "_level_skforecast": [0, 0, 1, 1, 2, 2],
            "value": [1, 2, 3, 4, 5, 6],
        })
        targets = ["product_a", "product_b", "product_c"]

        id_map, unique_ids = explainability.create_series_id_mappings(
            df, targets
        )

        assert id_map[0] == "product_a"
        assert id_map[1] == "product_b"
        assert id_map[2] == "product_c"
        assert unique_ids == [0, 1, 2]

    def test_more_series_than_targets(self):
        """Test with more series than target names."""
        df = pd.DataFrame({
            "_level_skforecast": [0, 1, 2, 3],
            "value": [1, 2, 3, 4],
        })
        targets = ["product_a", "product_b"]

        id_map, _ = explainability.create_series_id_mappings(df, targets)

        assert id_map[0] == "product_a"
        assert id_map[2] == "Series_2"  # Falls back to auto naming


class TestPrepareInstanceForExplanation:
    """Tests for prepare_instance_for_explanation function."""

    def test_valid_instance(self, sample_dataframe):
        """Test preparing valid instance."""
        features = ["promo_a", "promo_b", "weekend"]
        array, instance = explainability.prepare_instance_for_explanation(
            sample_dataframe, 0, features
        )

        assert isinstance(array, np.ndarray)
        assert array.dtype == np.float64
        assert len(array) == 3

    def test_out_of_bounds(self, sample_dataframe):
        """Test with out of bounds index."""
        features = ["promo_a"]
        with pytest.raises(IndexError, match="out of bounds"):
            explainability.prepare_instance_for_explanation(
                sample_dataframe, 1000, features
            )

    def test_missing_feature(self, sample_dataframe):
        """Test with missing feature."""
        features = ["nonexistent_feature"]
        with pytest.raises(ValueError, match="not found"):
            explainability.prepare_instance_for_explanation(
                sample_dataframe, 0, features
            )


class TestValidateExplainerFeatures:
    """Tests for validate_explainer_features function."""

    def test_exact_match(self):
        """Test exact feature match."""
        explainer_features = ["a", "b", "c"]
        data_features = ["a", "b", "c"]
        assert explainability.validate_explainer_features(
            explainer_features, data_features, strict=True
        )

    def test_strict_mismatch(self):
        """Test strict mode mismatch."""
        explainer_features = ["a", "b", "c"]
        data_features = ["a", "c", "b"]
        with pytest.raises(ValueError, match="Feature mismatch"):
            explainability.validate_explainer_features(
                explainer_features, data_features, strict=True
            )

    def test_non_strict_match(self):
        """Test non-strict mode with subset."""
        explainer_features = ["a", "b"]
        data_features = ["a", "b", "c"]
        assert explainability.validate_explainer_features(
            explainer_features, data_features, strict=False
        )

    def test_non_strict_missing(self):
        """Test non-strict mode with missing features."""
        explainer_features = ["a", "b", "c"]
        data_features = ["a", "b"]
        with pytest.raises(ValueError, match="Missing features"):
            explainability.validate_explainer_features(
                explainer_features, data_features, strict=False
            )


class TestFormatInstanceForDisplay:
    """Tests for format_instance_for_display function."""

    def test_basic_formatting(self):
        """Test basic instance formatting."""
        instance = pd.Series({"a": 0.123456, "b": 0.987654})
        result = explainability.format_instance_for_display(
            instance, ["a", "b"], decimals=2
        )
        assert "0.12" in result
        assert "0.99" in result

    def test_missing_features(self):
        """Test with missing features."""
        instance = pd.Series({"a": 0.123})
        result = explainability.format_instance_for_display(
            instance, ["a", "nonexistent"], decimals=2
        )
        assert "0.12" in result
        assert "nonexistent" not in result
