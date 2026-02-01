"""
Fidelity metrics for evaluating SHAP interaction explanations.

This module provides functions to calculate explanation fidelity metrics
including sign agreement, false positive rates, and interaction analysis.
"""

from typing import Union, Tuple, Optional
import numpy as np
import numpy.typing as npt


def calculate_sign_agreement(
    shap_iq_values: Union[npt.NDArray[np.floating], list],
    ground_truth_interactions: Union[npt.NDArray[np.floating], list],
) -> float:
    """
    Compare the sign of SHAP-IQ interaction values against ground truth.

    Calculates the proportion of interactions where the sign of SHAP-IQ values
    matches the sign of ground truth interaction effects. Only considers
    interactions where ground truth is non-zero.

    Args:
        shap_iq_values: SHAP-IQ interaction values from the explainer
        ground_truth_interactions: Ground truth interaction effect values

    Returns:
        float: Proportion of interactions where sign(SHAP) == sign(GT).
               Returns np.nan if no ground truth interactions exist.

    Raises:
        TypeError: If inputs are not array-like
        ValueError: If array lengths don't match

    Example:
        >>> shap_vals = np.array([-0.12, 0.05, -0.08])
        >>> gt_vals = np.array([-0.15, 0.0, -0.20])
        >>> calculate_sign_agreement(shap_vals, gt_vals)
        1.0  # 100% agreement on non-zero interactions
    """
    # Convert to numpy arrays if needed
    shap_iq_values = np.asarray(shap_iq_values, dtype=np.float64)
    ground_truth_interactions = np.asarray(
        ground_truth_interactions, dtype=np.float64
    )

    # Validate inputs
    if shap_iq_values.shape != ground_truth_interactions.shape:
        raise ValueError(
            f"Shape mismatch: SHAP {shap_iq_values.shape} vs "
            f"GT {ground_truth_interactions.shape}"
        )

    # Only consider points where ground truth interaction exists
    mask = ground_truth_interactions != 0

    if np.sum(mask) == 0:
        return np.nan

    # Calculate agreement: (sign(SHAP) == sign(GT))
    agreement = np.sign(shap_iq_values[mask]) == np.sign(
        ground_truth_interactions[mask]
    )

    return float(np.mean(agreement))





def extract_interaction_value(
    interaction_values: object,
    feature1: str,
    feature2: str,
    feature_list: list,
) -> float:
    """
    Extract a specific interaction value from SHAP-IQ results.

    Args:
        interaction_values: InteractionValues object from shapiq explainer
        feature1: Name of first feature in the interaction pair
        feature2: Name of second feature in the interaction pair
        feature_list: List of all feature names in order (must match explainer)

    Returns:
        float: The interaction value for the feature pair, or 0.0 if not found

    Raises:
        ValueError: If features are not in feature_list

    Example:
        >>> features = ['promo_a', 'promo_b', 'weekend']
        >>> val = extract_interaction_value(iv, 'promo_a', 'promo_b', features)
    """
    try:
        idx1 = feature_list.index(feature1)
        idx2 = feature_list.index(feature2)
    except ValueError as e:
        raise ValueError(
            f"Feature not found in feature_list: {str(e)}"
        )

    try:
        # Try direct access to interaction matrix
        if hasattr(interaction_values, "values"):
            if len(interaction_values.values.shape) == 2:
                return float(interaction_values.values[idx1, idx2])

        # Try interaction attribute
        if hasattr(interaction_values, "interactions"):
            return float(interaction_values.interactions[idx1, idx2])

        return 0.0
    except (IndexError, AttributeError, TypeError):
        return 0.0


def compute_magnitude_agreement(
    shap_iq_values: Union[npt.NDArray[np.floating], list],
    ground_truth_interactions: Union[npt.NDArray[np.floating], list],
    tolerance: float = 0.05,
) -> float:
    """
    Compare magnitude of SHAP-IQ values against ground truth.

    Calculates the proportion of interactions within a tolerance band
    of ground truth magnitude.

    Args:
        shap_iq_values: SHAP-IQ interaction values
        ground_truth_interactions: Ground truth interaction values
        tolerance: Acceptable relative difference (default 0.05 = 5%)

    Returns:
        float: Proportion of interactions within tolerance

    Example:
        >>> shap_vals = np.array([-0.14, -0.16])
        >>> gt_vals = np.array([-0.15, -0.15])
        >>> compute_magnitude_agreement(shap_vals, gt_vals, tolerance=0.1)
        1.0  # Both within 10% of ground truth
    """
    shap_iq_values = np.asarray(shap_iq_values, dtype=np.float64)
    ground_truth_interactions = np.asarray(
        ground_truth_interactions, dtype=np.float64
    )

    if shap_iq_values.shape != ground_truth_interactions.shape:
        raise ValueError("Shape mismatch between SHAP and GT arrays")

    # Only consider non-zero ground truth
    mask = ground_truth_interactions != 0

    if np.sum(mask) == 0:
        return np.nan

    # Calculate relative difference
    relative_diff = np.abs(
        (shap_iq_values[mask] - ground_truth_interactions[mask])
        / (np.abs(ground_truth_interactions[mask]) + 1e-10)
    )

    agreement = relative_diff <= tolerance

    return float(np.mean(agreement))


def compute_false_positive_rate(
    shap_iq_values: Union[npt.NDArray[np.floating], list],
    control_mask: Union[npt.NDArray[np.bool_], list],
    threshold: float = 0.01,
) -> float:
    """
    Compute False Positive Rate: significant interactions detected on control.

    On a control series (where no interactions should exist), measures the
    proportion of instances with SHAP interaction magnitudes above threshold.

    Args:
        shap_iq_values: SHAP-IQ interaction values for control series
        control_mask: Boolean mask of control instances
        threshold: Magnitude threshold for "significant" interaction

    Returns:
        float: FPR = # significant interactions / total control instances

    Example:
        >>> shap_vals = np.array([0.001, 0.002, 0.15, 0.005])
        >>> control_mask = np.array([True, True, True, True])
        >>> compute_false_positive_rate(shap_vals, control_mask, threshold=0.01)
        0.25  # 1 out of 4 above threshold
    """
    shap_iq_values = np.asarray(shap_iq_values, dtype=np.float64)
    control_mask = np.asarray(control_mask, dtype=np.bool_)

    control_values = shap_iq_values[control_mask]

    if len(control_values) == 0:
        return np.nan

    # Count significant interactions on control
    significant = np.abs(control_values) > threshold

    return float(np.mean(significant))


def calculate_correlation_with_accuracy(
    fidelity_scores: Union[npt.NDArray[np.floating], list],
    accuracy_scores: Union[npt.NDArray[np.floating], list],
) -> Tuple[float, float]:
    """
    Calculate correlation between explanation fidelity and model accuracy.

    Measures whether better explanations correlate with better model predictions,
    which would validate explanation quality.

    Args:
        fidelity_scores: Explanation fidelity scores for instances
        accuracy_scores: Prediction accuracy scores for same instances

    Returns:
        Tuple[float, float]: (correlation coefficient, p-value)

    Raises:
        ValueError: If array lengths don't match

    Example:
        >>> fidelity = np.array([0.8, 0.9, 0.7, 0.85])
        >>> accuracy = np.array([0.92, 0.95, 0.88, 0.93])
        >>> corr, pval = calculate_correlation_with_accuracy(fidelity, accuracy)
    """
    fidelity_scores = np.asarray(fidelity_scores, dtype=np.float64)
    accuracy_scores = np.asarray(accuracy_scores, dtype=np.float64)

    if fidelity_scores.shape != accuracy_scores.shape:
        raise ValueError("Shape mismatch between fidelity and accuracy arrays")

    if len(fidelity_scores) < 2:
        raise ValueError("Need at least 2 samples for correlation")

    # Calculate Pearson correlation
    from scipy import stats
    
    correlation, p_value = stats.pearsonr(fidelity_scores, accuracy_scores)

    return float(correlation), float(p_value)


def interpret_sign_agreement(agreement_score: float) -> str:
    """
    Provide human-readable interpretation of sign agreement score.

    Args:
        agreement_score: Sign agreement score (0.0 to 1.0)

    Returns:
        str: Interpretation text

    Example:
        >>> interpret_sign_agreement(0.85)
        '✓ EXCELLENT: Model captures interaction direction consistently'
    """
    if np.isnan(agreement_score):
        return "⚠ NO DATA: No ground truth interactions to evaluate"
    elif agreement_score >= 0.8:
        return (
            "✓ EXCELLENT: Model captures interaction direction consistently"
        )
    elif agreement_score >= 0.6:
        return "◐ GOOD: Model mostly captures interaction direction"
    elif agreement_score >= 0.5:
        return "△ FAIR: Model captures direction slightly better than random"
    else:
        return "✗ POOR: Model fails to capture interaction direction"
