"""
Unit tests for data_processing module.
"""

import pytest
import pandas as pd
import numpy as np
from src import data_processing


class TestCreatePromoFeatures:
    """Tests for create_promo_features function."""

    def test_basic_promo_transition(self):
        """Test basic promotion start detection."""
        df = pd.DataFrame({"promo": [0, 0, 1, 1, 0, 1]})
        result = data_processing.create_promo_features(df, "promo")

        # Should be [NaN, 0, 1, 0, 0, 1]
        assert result.iloc[2] == 1  # Transition from 0 to 1
        assert result.iloc[3] == 0  # No transition
        assert result.iloc[5] == 1  # Transition from 0 to 1

    def test_all_zeros(self):
        """Test with all zeros."""
        df = pd.DataFrame({"promo": [0, 0, 0, 0]})
        result = data_processing.create_promo_features(df, "promo")

        # All should be 0 (except first which is NaN)
        assert result.iloc[1:].sum() == 0

    def test_all_ones(self):
        """Test with all ones."""
        df = pd.DataFrame({"promo": [1, 1, 1, 1]})
        result = data_processing.create_promo_features(df, "promo")

        # No transitions from 0 to 1, so all zeros
        assert result.sum() == 0  # All values are 0
        assert len(result) == 4

    def test_missing_column(self):
        """Test with missing column."""
        df = pd.DataFrame({"other": [0, 1, 0]})

        with pytest.raises(KeyError, match="not found"):
            data_processing.create_promo_features(df, "promo")

    def test_non_binary_values(self):
        """Test with non-binary values."""
        df = pd.DataFrame({"promo": [0, 1, 2, 1]})

        with pytest.raises(ValueError, match="non-binary"):
            data_processing.create_promo_features(df, "promo")


class TestSplitTrainTestByDays:
    """Tests for split_train_test_by_days function."""

    def test_basic_split(self):
        """Test basic train/test split."""
        dates = pd.date_range("2023-01-01", periods=365)
        df = pd.DataFrame({"value": range(365)}, index=dates)

        train, test = data_processing.split_train_test_by_days(df, 300)

        assert len(train) == 300
        assert len(test) == 65
        assert train.index[-1] < test.index[0]

    def test_invalid_train_days(self):
        """Test with invalid train_days."""
        df = pd.DataFrame({"value": range(100)})

        with pytest.raises(ValueError, match="positive"):
            data_processing.split_train_test_by_days(df, -10)

    def test_train_days_too_large(self):
        """Test when train_days >= data length."""
        df = pd.DataFrame({"value": range(100)})

        with pytest.raises(ValueError, match="less than data length"):
            data_processing.split_train_test_by_days(df, 150)

    def test_split_ratio(self):
        """Test specific split ratio."""
        df = pd.DataFrame({"value": range(1000)})
        train, test = data_processing.split_train_test_by_days(df, 750)

        assert len(train) / len(df) == 0.75
        assert len(test) / len(df) == 0.25


class TestValidateRequiredColumns:
    """Tests for validate_required_columns function."""

    def test_all_present(self):
        """Test when all columns present."""
        df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
        assert data_processing.validate_required_columns(df, ["a", "b"])

    def test_missing_column(self):
        """Test with missing column."""
        df = pd.DataFrame({"a": [1, 2]})

        with pytest.raises(ValueError, match="Missing required columns"):
            data_processing.validate_required_columns(df, ["a", "b"])

    def test_empty_dataframe(self):
        """Test with empty dataframe."""
        df = pd.DataFrame()

        with pytest.raises(ValueError):
            data_processing.validate_required_columns(df, ["a"])

    def test_subset_present(self):
        """Test with only subset of required columns present."""
        df = pd.DataFrame({"a": [1, 2], "b": [3, 4], "c": [5, 6]})

        # Should pass - has all required
        assert data_processing.validate_required_columns(df, ["a", "b"])

        # Should fail - missing d
        with pytest.raises(ValueError):
            data_processing.validate_required_columns(df, ["a", "b", "d"])


class TestGetDatetimeRange:
    """Tests for get_datetime_range function."""

    def test_basic_datetime_index(self):
        """Test with datetime index."""
        dates = pd.date_range("2023-01-01", periods=10)
        df = pd.DataFrame({"value": range(10)}, index=dates)

        min_date, max_date = data_processing.get_datetime_range(df)

        assert min_date == pd.Timestamp("2023-01-01")
        assert max_date == pd.Timestamp("2023-01-10")

    def test_datetime_column(self):
        """Test with datetime column as index."""
        dates = pd.date_range("2023-01-01", periods=5)
        df = pd.DataFrame(
            {"value": range(5)},
            index=dates,
        )

        min_date, max_date = data_processing.get_datetime_range(df)

        assert min_date == pd.Timestamp("2023-01-01")
        assert max_date == pd.Timestamp("2023-01-05")

    def test_non_datetime_index(self):
        """Test with non-datetime index."""
        df = pd.DataFrame({"value": range(10)})

        with pytest.raises(TypeError, match="datetime"):
            data_processing.get_datetime_range(df)


class TestComputeDataStatistics:
    """Tests for compute_data_statistics function."""

    def test_basic_statistics(self):
        """Test basic statistics computation."""
        df = pd.DataFrame({"a": [1, 2, 3, 4, 5], "b": [2, 4, 6, 8, 10]})

        stats = data_processing.compute_data_statistics(df)

        assert "a" in stats
        assert "b" in stats

    def test_numeric_only(self):
        """Test numeric_only parameter."""
        df = pd.DataFrame({
            "a": [1, 2, 3],
            "b": ["x", "y", "z"],
        })

        stats = data_processing.compute_data_statistics(
            df, numeric_only=True
        )

        # Only numeric should be included
        assert isinstance(stats, dict)
