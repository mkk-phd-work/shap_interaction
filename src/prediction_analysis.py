"""
Prediction analysis utilities.

Functions for generating predictions, computing metrics, and analyzing errors.
"""

from typing import Dict, List, Tuple, Optional
import pandas as pd
import numpy as np
import numpy.typing as npt


def restructure_predictions_by_product(
    predictions_df: pd.DataFrame, level_col: str = "level"
) -> Dict[str, npt.NDArray[np.floating]]:
    """
    Restructure multi-level predictions into dict by product.

    Args:
        predictions_df: Predictions DataFrame with 'level' and 'pred' columns
        level_col: Name of column containing product/series level

    Returns:
        Dict[str, ndarray]: {product_name: predictions_array}

    Raises:
        KeyError: If required columns missing

    Example:
        >>> pred_df = pd.DataFrame({
        ...     'level': ['prod_a', 'prod_b', 'prod_a', 'prod_b'],
        ...     'pred': [1.0, 2.0, 1.5, 2.5]
        ... })
        >>> result = restructure_predictions_by_product(pred_df)
        >>> result['prod_a']
        array([1.0, 1.5])
    """
    required_cols = [level_col, "pred"]
    missing = [c for c in required_cols if c not in predictions_df.columns]
    if missing:
        raise KeyError(f"Missing required columns: {missing}")

    predictions_dict = {}
    for level in predictions_df[level_col].unique():
        level_data = predictions_df[predictions_df[level_col] == level]
        predictions_dict[level] = level_data["pred"].values

    return predictions_dict


def compute_error_metrics(
    y_true: npt.NDArray[np.floating],
    y_pred: npt.NDArray[np.floating],
) -> Dict[str, float]:
    """
    Compute MAE, RMSE, and MAPE error metrics.

    Args:
        y_true: Ground truth values
        y_pred: Predicted values

    Returns:
        Dict with MAE, RMSE, MAPE metrics

    Raises:
        ValueError: If arrays have different shapes

    Example:
        >>> y_true = np.array([1.0, 2.0, 3.0])
        >>> y_pred = np.array([1.1, 2.1, 2.9])
        >>> metrics = compute_error_metrics(y_true, y_pred)
        >>> metrics['mae']
        0.06666...
    """
    y_true = np.asarray(y_true, dtype=np.float64)
    y_pred = np.asarray(y_pred, dtype=np.float64)

    if y_true.shape != y_pred.shape:
        raise ValueError(
            f"Shape mismatch: y_true {y_true.shape} vs y_pred {y_pred.shape}"
        )

    errors = np.abs(y_true - y_pred)

    mae = float(np.mean(errors))
    rmse = float(np.sqrt(np.mean((y_true - y_pred) ** 2)))

    # MAPE with small epsilon to avoid division by zero
    epsilon = 1e-10
    mape = float(
        np.mean(errors / (np.abs(y_true) + epsilon))
    ) * 100

    return {"mae": mae, "rmse": rmse, "mape": mape}


def compute_error_by_scenario(
    y_true: npt.NDArray[np.floating],
    y_pred: npt.NDArray[np.floating],
    scenario_mask: npt.NDArray[np.bool_],
) -> Dict[str, float]:
    """
    Compute error metrics for instances matching a scenario.

    Args:
        y_true: Ground truth values
        y_pred: Predicted values
        scenario_mask: Boolean mask for instances in scenario

    Returns:
        Dict with error metrics for scenario

    Raises:
        ValueError: If no matching instances

    Example:
        >>> y_true = np.array([1.0, 2.0, 3.0, 4.0])
        >>> y_pred = np.array([1.1, 2.1, 3.1, 4.1])
        >>> mask = np.array([True, False, True, False])
        >>> metrics = compute_error_by_scenario(y_true, y_pred, mask)
        >>> metrics['mae']
        0.1
    """
    y_true = np.asarray(y_true, dtype=np.float64)
    y_pred = np.asarray(y_pred, dtype=np.float64)
    scenario_mask = np.asarray(scenario_mask, dtype=np.bool_)

    scenario_indices = np.where(scenario_mask)[0]
    if len(scenario_indices) == 0:
        raise ValueError("No instances matching scenario mask")

    y_true_scenario = y_true[scenario_indices]
    y_pred_scenario = y_pred[scenario_indices]

    return compute_error_metrics(y_true_scenario, y_pred_scenario)


def compute_metrics_by_scenario(
    test_data: pd.DataFrame,
    predictions_dict: Dict[str, npt.NDArray[np.floating]],
    target_cols: List[str],
    scenarios: Optional[Dict[str, npt.NDArray[np.bool_]]] = None,
) -> Dict[str, Dict[str, Dict[str, float]]]:
    """
    Compute error metrics for each product across defined scenarios.

    Args:
        test_data: Test DataFrame with actual values and scenario columns
        predictions_dict: Dict of predictions by product
        target_cols: List of target column names (must match predictions_dict)
        scenarios: Dict mapping scenario_name to boolean mask

    Returns:
        Dict[product][scenario][metric] = value

    Example:
        >>> test_data = pd.DataFrame({
        ...     'product_a': [1.0, 2.0, 3.0],
        ...     'promo_a': [0, 1, 0],
        ... })
        >>> preds = {'product_a': np.array([1.1, 2.1, 3.1])}
        >>> scenarios = {'promo': test_data['promo_a'] > 0}
        >>> metrics = compute_metrics_by_scenario(
        ...     test_data, preds, ['product_a'], scenarios
        ... )
    """
    if scenarios is None:
        scenarios = {
            "all": np.ones(len(test_data), dtype=bool),
        }

    results = {}

    for product in target_cols:
        if product not in predictions_dict:
            continue

        y_true = test_data[product].values
        y_pred = predictions_dict[product]

        results[product] = {}

        for scenario_name, mask in scenarios.items():
            try:
                results[product][scenario_name] = compute_error_by_scenario(
                    y_true, y_pred, mask
                )
            except ValueError:
                # No instances in this scenario for this product
                results[product][scenario_name] = {
                    "mae": np.nan,
                    "rmse": np.nan,
                    "mape": np.nan,
                }

    return results


def get_worst_predictions(
    y_true: npt.NDArray[np.floating],
    y_pred: npt.NDArray[np.floating],
    top_n: int = 10,
) -> Tuple[npt.NDArray[np.int_], npt.NDArray[np.floating]]:
    """
    Get indices and error values for worst predictions.

    Args:
        y_true: Ground truth values
        y_pred: Predicted values
        top_n: Number of worst predictions to return

    Returns:
        Tuple[indices, errors]: Indices and error values

    Example:
        >>> y_true = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        >>> y_pred = np.array([1.1, 4.0, 3.2, 3.5, 5.5])
        >>> indices, errors = get_worst_predictions(y_true, y_pred, top_n=2)
        >>> indices
        array([1, 4])
    """
    y_true = np.asarray(y_true, dtype=np.float64)
    y_pred = np.asarray(y_pred, dtype=np.float64)

    errors = np.abs(y_true - y_pred)
    worst_indices = np.argsort(-errors)[:top_n]
    worst_errors = errors[worst_indices]

    return worst_indices, worst_errors
