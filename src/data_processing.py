"""
Data processing utilities.

Functions for loading, preprocessing, and preparing data for analysis.
"""

from typing import Dict, List, Tuple, Optional
import pandas as pd
import numpy as np
import numpy.typing as npt


def create_promo_features(
    df: pd.DataFrame, column_name: str
) -> pd.Series:
    """
    Create binary feature for promotion start events.

    Flags transitions: 1 if promo is ON today but was OFF yesterday, else 0.

    Args:
        df: DataFrame with time-indexed promotion column
        column_name: Name of promotion column

    Returns:
        pd.Series: Binary series with promotion start flags

    Raises:
        KeyError: If column_name not in DataFrame
        ValueError: If column contains non-binary values

    Example:
        >>> df = pd.DataFrame({'promo': [0, 0, 1, 1, 0]})
        >>> starts = create_promo_features(df, 'promo')
        >>> starts.tolist()
        [nan, 0, 1, 0, 0]
    """
    if column_name not in df.columns:
        raise KeyError(f"Column '{column_name}' not found in DataFrame")

    # Check values are binary
    unique_vals = df[column_name].unique()
    if not set(unique_vals).issubset({0, 1, np.nan}):
        raise ValueError(
            f"Column '{column_name}' contains non-binary values: {unique_vals}"
        )

    # Create transition feature
    new_series = (
        (df[column_name] == 1) & (df[column_name].shift(1) == 0)
    ).astype(int)

    return new_series


def split_train_test_by_days(
    data: pd.DataFrame, train_days: int
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Split data into train/test by keeping last N days for test.

    Args:
        data: Time-indexed DataFrame
        train_days: Number of days to use for training
                   (remaining days go to test)

    Returns:
        Tuple[train_df, test_df]: Split data

    Raises:
        ValueError: If not enough data or invalid train_days

    Example:
        >>> df = pd.DataFrame({'value': range(365)}, 
        ...                    index=pd.date_range('2023-01-01', periods=365))
        >>> train, test = split_train_test_by_days(df, 300)
        >>> len(train), len(test)
        (300, 65)
    """
    if train_days <= 0:
        raise ValueError(f"train_days must be positive, got {train_days}")

    if train_days >= len(data):
        raise ValueError(
            f"train_days ({train_days}) must be less than data length "
            f"({len(data)})"
        )

    split_idx = -len(data) + train_days
    train_data = data.iloc[split_idx : len(data) - (len(data) - train_days)]
    test_data = data.iloc[len(data) - (len(data) - train_days) :]

    # Alternative clearer approach
    test_size = len(data) - train_days
    train_data = data.iloc[:-test_size]
    test_data = data.iloc[-test_size:]

    return train_data, test_data


def validate_required_columns(
    df: pd.DataFrame, required_cols: List[str]
) -> bool:
    """
    Validate that DataFrame contains required columns.

    Args:
        df: DataFrame to validate
        required_cols: List of required column names

    Returns:
        bool: True if all columns present

    Raises:
        ValueError: If any required columns missing

    Example:
        >>> df = pd.DataFrame({'a': [1], 'b': [2]})
        >>> validate_required_columns(df, ['a', 'b'])
        True
        >>> validate_required_columns(df, ['a', 'c'])
        ValueError: ...
    """
    missing = [col for col in required_cols if col not in df.columns]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}\n"
            f"Available columns: {list(df.columns)}"
        )

    return True


def get_datetime_range(
    data: pd.DataFrame, index_col: Optional[str] = None
) -> Tuple[pd.Timestamp, pd.Timestamp]:
    """
    Get min and max datetime from indexed DataFrame.

    Args:
        data: DataFrame (should have datetime index)
        index_col: Column to use if data isn't indexed (optional)

    Returns:
        Tuple[min_date, max_date]: Date range

    Raises:
        TypeError: If index is not datetime-like

    Example:
        >>> df = pd.DataFrame({'v': [1, 2]}, 
        ...                    index=pd.date_range('2023-01-01', periods=2))
        >>> start, end = get_datetime_range(df)
    """
    if index_col:
        dates = pd.to_datetime(data[index_col])
    else:
        dates = data.index

    if not isinstance(dates, pd.DatetimeIndex):
        raise TypeError(
            f"Expected datetime index, got {type(dates).__name__}"
        )

    return dates.min(), dates.max()


def compute_data_statistics(
    data: pd.DataFrame, numeric_only: bool = True
) -> Dict[str, Dict[str, float]]:
    """
    Compute descriptive statistics for DataFrame.

    Args:
        data: DataFrame to analyze
        numeric_only: Only include numeric columns

    Returns:
        Dict with statistics per column

    Example:
        >>> df = pd.DataFrame({'a': [1, 2, 3], 'b': [4, 5, 6]})
        >>> stats = compute_data_statistics(df)
        >>> stats['a']['mean']
        2.0
    """
    return data.describe(include="all" if not numeric_only else "number").to_dict()
