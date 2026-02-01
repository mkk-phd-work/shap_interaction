"""
SHAP-IQ explainability utilities.

This module provides utilities for initializing explainers, extracting features,
and generating explanations for instances.
"""

from typing import Dict, List, Tuple, Optional
import pandas as pd
import numpy as np
import numpy.typing as npt


def extract_interaction_value(interaction_values, feature_names, feat1_name, feat2_name):
    """
    Extract interaction value between two features by name.
    
    Parameters:
    -----------
    interaction_values : InteractionValues
        SHAP-IQ interaction values object
    feature_names : list
        List of feature names in order
    feat1_name : str
        Name of first feature
    feat2_name : str
        Name of second feature
    
    Returns:
    --------
    float or None
        The interaction value, or None if pair not found
    """
    interactions_dict = interaction_values.interactions
    
    # Get indices of the features
    try:
        idx1 = feature_names.index(feat1_name)
        idx2 = feature_names.index(feat2_name)
    except ValueError:
        return None
    
    # Create normalized key (smaller index first)
    key = (min(idx1, idx2), max(idx1, idx2))
    
    # Check both possible orderings
    if key in interactions_dict:
        return interactions_dict[key]
    elif (key[1], key[0]) in interactions_dict:
        return interactions_dict[(key[1], key[0])]
    
    return None


def extract_feature_order(
    X_data: pd.DataFrame, exclude_cols: Optional[List[str]] = None
) -> List[str]:
    """
    Extract feature names in order, optionally excluding specific columns.

    Args:
        X_data: DataFrame containing features
        exclude_cols: List of column names to exclude (default: ['_level_skforecast'])

    Returns:
        List[str]: Ordered list of feature names

    Example:
        >>> X = pd.DataFrame({'a': [1, 2], 'b': [3, 4], '_level': [0, 1]})
        >>> extract_feature_order(X, exclude_cols=['_level'])
        ['a', 'b']
    """
    if exclude_cols is None:
        exclude_cols = ["_level_skforecast"]

    feature_order = [col for col in X_data.columns if col not in exclude_cols]

    return feature_order


def get_feature_indices(
    feature_names: List[str], target_features: List[str]
) -> Tuple[List[int], List[str]]:
    """
    Get indices of target features in feature list.

    Args:
        feature_names: Complete list of all features
        target_features: Features to find indices for

    Returns:
        Tuple[List[int], List[str]]: (indices, found_features)

    Raises:
        ValueError: If target features not found

    Example:
        >>> features = ['promo_a', 'promo_b', 'weekend']
        >>> indices, found = get_feature_indices(features, ['promo_a', 'promo_b'])
        >>> indices
        [0, 1]
    """
    indices = []
    found_features = []

    for target in target_features:
        try:
            idx = feature_names.index(target)
            indices.append(idx)
            found_features.append(target)
        except ValueError:
            # Try partial matching
            partial_matches = [
                i for i, f in enumerate(feature_names) if target in f
            ]
            if partial_matches:
                indices.append(partial_matches[0])
                found_features.append(feature_names[partial_matches[0]])

    if not indices:
        raise ValueError(
            f"None of {target_features} found in {feature_names}"
        )

    return indices, found_features


def create_series_id_mappings(
    X_train: pd.DataFrame, target_cols: List[str]
) -> Tuple[Dict[int, str], List[int]]:
    """
    Create mappings between series IDs and human-readable names.

    Args:
        X_train: Training data with '_level_skforecast' column
        target_cols: List of target column names in original order

    Returns:
        Tuple containing:
            - id_map: Dict mapping series_id to series_name
            - unique_series_ids: Sorted list of unique series IDs

    Example:
        >>> X = pd.DataFrame({'_level_skforecast': [0, 0, 1, 1, 2, 2]})
        >>> targets = ['product_a', 'product_b', 'product_c']
        >>> id_map, ids = create_series_id_mappings(X, targets)
        >>> id_map[0]
        'product_a'
    """
    unique_series_ids = sorted(X_train["_level_skforecast"].unique())

    id_map = {}
    for i, series_id in enumerate(unique_series_ids):
        if i < len(target_cols):
            id_map[series_id] = target_cols[i]
        else:
            id_map[series_id] = f"Series_{series_id}"

    return id_map, unique_series_ids


def prepare_instance_for_explanation(
    X_train: pd.DataFrame,
    instance_idx: int,
    feature_names: List[str],
) -> Tuple[npt.NDArray[np.floating], pd.Series]:
    """
    Prepare a single instance for explanation.

    Args:
        X_train: Training data
        instance_idx: Index of instance to explain
        feature_names: List of feature names in correct order

    Returns:
        Tuple[ndarray, Series]: (feature_array, original_instance)

    Raises:
        IndexError: If instance_idx out of bounds
        ValueError: If features not in X_train

    Example:
        >>> X = pd.DataFrame({'a': [1, 2, 3], 'b': [4, 5, 6]})
        >>> array, orig = prepare_instance_for_explanation(X, 0, ['a', 'b'])
    """
    if instance_idx >= len(X_train) or instance_idx < -len(X_train):
        raise IndexError(
            f"Instance index {instance_idx} out of bounds for "
            f"dataset with {len(X_train)} rows"
        )

    # Get the instance
    instance = X_train.iloc[instance_idx]

    # Check all features exist
    missing_features = [f for f in feature_names if f not in X_train.columns]
    if missing_features:
        raise ValueError(
            f"Features not found in X_train: {missing_features}"
        )

    # Extract features in correct order
    feature_array = instance[feature_names].to_numpy().astype(np.float64)

    return feature_array, instance


def validate_explainer_features(
    explainer_feature_names: List[str],
    data_feature_names: List[str],
    strict: bool = True,
) -> bool:
    """
    Validate that explainer features match data features.

    Args:
        explainer_feature_names: Features the explainer was trained on
        data_feature_names: Features in current data
        strict: If True, order and exact match required

    Returns:
        bool: True if features are compatible

    Raises:
        ValueError: If features are incompatible (strict mode)

    Example:
        >>> explainer_features = ['a', 'b', 'c']
        >>> data_features = ['a', 'b', 'c']
        >>> validate_explainer_features(explainer_features, data_features)
        True
    """
    if strict:
        if explainer_feature_names != data_feature_names:
            raise ValueError(
                f"Feature mismatch:\n"
                f"  Explainer: {explainer_feature_names}\n"
                f"  Data: {data_feature_names}"
            )
    else:
        explainer_set = set(explainer_feature_names)
        data_set = set(data_feature_names)
        if not explainer_set.issubset(data_set):
            raise ValueError(
                f"Missing features: {explainer_set - data_set}"
            )

    return True


def format_instance_for_display(
    instance: pd.Series, feature_names: List[str], decimals: int = 4
) -> str:
    """
    Format instance values for display/logging.

    Args:
        instance: Series containing feature values
        feature_names: Features to display
        decimals: Number of decimal places

    Returns:
        str: Formatted feature values

    Example:
        >>> s = pd.Series({'a': 0.123456, 'b': 0.987654})
        >>> format_instance_for_display(s, ['a', 'b'], decimals=2)
        'a: 0.12\\nb: 0.99'
    """
    lines = []
    for name in feature_names:
        if name in instance.index:
            value = instance[name]
            lines.append(f"{name}: {value:.{decimals}f}")

    return "\n".join(lines)
