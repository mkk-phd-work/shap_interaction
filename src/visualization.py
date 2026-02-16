"""
Visualization utilities.

Functions for creating plots and visualizations.
"""

from typing import Dict, List, Optional, Tuple
import numpy as np
import numpy.typing as npt
import pandas as pd
import matplotlib.pyplot as plt


def create_scenario_color_map(
    scenario_names: List[str],
) -> Dict[str, str]:
    """
    Create color mapping for scenarios.

    Args:
        scenario_names: Names of scenarios to color

    Returns:
        Dict[scenario_name] -> color

    Example:
        >>> scenarios = ['No Promo', 'Promo A', 'Promo B']
        >>> colors = create_scenario_color_map(scenarios)
        >>> colors['No Promo']
        'green'
    """
    default_colors = {
        "No Promo": "green",
        "No Promotion": "green",
        "Only Promo A": "orange",
        "Promo A": "orange",
        "Only Promo B": "red",
        "Promo B": "red",
        "Both Promos": "darkred",
        "Promo A and B": "darkred",
    }

    color_map = {}
    color_palette = [
        "steelblue",
        "coral",
        "seagreen",
        "orchid",
        "gold",
        "crimson",
    ]

    for i, scenario in enumerate(scenario_names):
        if scenario in default_colors:
            color_map[scenario] = default_colors[scenario]
        else:
            color_map[scenario] = color_palette[i % len(color_palette)]

    return color_map


def format_metric_for_display(
    metric_dict: Dict[str, float], decimals: int = 2
) -> str:
    """
    Format metric dictionary for display.

    Args:
        metric_dict: Dictionary of metrics
        decimals: Number of decimal places

    Returns:
        str: Formatted metrics

    Example:
        >>> metrics = {'mae': 1.2345, 'rmse': 2.3456}
        >>> format_metric_for_display(metrics, decimals=2)
        'mae: 1.23, rmse: 2.35'
    """
    lines = []
    for key, value in metric_dict.items():
        if isinstance(value, (int, float)):
            lines.append(f"{key}: {value:.{decimals}f}")
        else:
            lines.append(f"{key}: {value}")

    return ", ".join(lines)


def get_figure_config(
    figsize: Optional[Tuple[int, int]] = None,
    style: str = "seaborn-v0_8-whitegrid",
) -> Dict:
    """
    Get matplotlib configuration.

    Args:
        figsize: Figure size (width, height)
        style: Matplotlib style

    Returns:
        Dict with config parameters

    Example:
        >>> config = get_figure_config(figsize=(12, 6))
        >>> config['figsize']
        (12, 6)
    """
    return {
        "figsize": figsize or (10, 6),
        "style": style,
        "dpi": 100,
        "bbox_inches": "tight",
    }


def add_grid_to_axes(
    ax, alpha: float = 0.3, axis: str = "both"
) -> None:
    """
    Add grid to matplotlib axes.

    Args:
        ax: Matplotlib axes object
        alpha: Transparency (0-1)
        axis: Which axis ('x', 'y', or 'both')

    Example:
        >>> fig, ax = plt.subplots()
        >>> add_grid_to_axes(ax, alpha=0.5, axis='y')
    """
    ax.grid(True, alpha=alpha, axis=axis)


def annotate_bar_values(
    ax, bars, decimals: int = 1, fmt: Optional[str] = None
) -> None:
    """
    Annotate bar chart with values.

    Args:
        ax: Matplotlib axes with bars
        bars: Bar container from ax.bar()
        decimals: Number of decimals for float display
        fmt: Custom format string

    Example:
        >>> fig, ax = plt.subplots()
        >>> bars = ax.bar(['a', 'b'], [1.234, 5.678])
        >>> annotate_bar_values(ax, bars, decimals=2)
    """
    for bar in bars:
        height = bar.get_height()

        if fmt:
            label = fmt.format(height)
        elif isinstance(height, float):
            label = f"{height:.{decimals}f}"
        else:
            label = str(height)

        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            height,
            label,
            ha="center",
            va="bottom",
            fontsize=9,
        )


def create_metric_summary_table(
    metrics_dict: Dict[str, Dict[str, float]], decimals: int = 3
) -> pd.DataFrame:
    """
    Convert nested metrics dict to summary DataFrame.

    Args:
        metrics_dict: Dict[product][metric] = value
        decimals: Decimal places for rounding

    Returns:
        pd.DataFrame: Summary table

    Example:
        >>> metrics = {
        ...     'product_a': {'mae': 1.234, 'rmse': 2.345},
        ...     'product_b': {'mae': 0.987, 'rmse': 1.123}
        ... }
        >>> df = create_metric_summary_table(metrics)
    """
    df = pd.DataFrame(metrics_dict).T
    return df.round(decimals)

def plot_error_analysis_by_scenario(
    test_data: pd.DataFrame,
    predictions_dict: Dict[str, npt.NDArray],
    target_cols: List[str],
    scenarios: Dict[str, npt.NDArray[np.bool_]],
) -> None:
    """
    Create error analysis plots by scenario (no promotions, promo A, promo B, both).

    Generates bar charts (MAE by scenario) and scatter plots (errors over time).

    Args:
        test_data: DataFrame with test features including 'promo_a', 'promo_b'
        predictions_dict: Dict[product] -> predictions array
        target_cols: List of target column names (e.g., ['product_a_demand', ...])
        scenarios: Dict[scenario_name] -> boolean mask array

    Example:
        >>> scenarios = {
        ...     'No Promo': (test_data['promo_a'] == 0) & (test_data['promo_b'] == 0),
        ...     'Promo A': (test_data['promo_a'] > 0) & (test_data['promo_b'] == 0),
        ... }
        >>> plot_error_analysis_by_scenario(test_data, preds, cols, scenarios)
    """
    colors = ['green', 'orange', 'red', 'darkred']
    fig, axes = plt.subplots(2, 3, figsize=(15, 8))
    fig.suptitle('Error Analysis: How Promotions Create Interactions', 
                 fontsize=14, fontweight='bold')
    
    for col_idx, col in enumerate(target_cols):
        # Top row: Bar chart of MAE by scenario
        ax = axes[0, col_idx]
        y_true = test_data[col].values
        y_pred = predictions_dict[col]
        
        mae_values = []
        scenario_names = []
        valid_scenarios = []
        
        for scenario_name, mask in scenarios.items():
            indices = np.where(mask)[0]
            if len(indices) > 0:
                mae = np.mean(np.abs(y_true[indices] - y_pred[indices]))
                mae_values.append(mae)
                scenario_names.append(scenario_name)
                valid_scenarios.append(scenario_name)
        
        bars = ax.bar(valid_scenarios, mae_values, 
                     color=colors[:len(valid_scenarios)], 
                     alpha=0.7, edgecolor='black')
        ax.set_title(f'{col}', fontweight='bold')
        ax.set_ylabel('MAE')
        ax.tick_params(axis='x', rotation=45)
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add value labels
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.1f}', ha='center', va='bottom', fontsize=9)
        
        # Bottom row: Scatter of errors by scenario
        ax = axes[1, col_idx]
        dates = np.arange(len(test_data))
        
        for scenario_name, mask in scenarios.items():
            indices = np.where(mask)[0]
            if len(indices) > 0:
                color_idx = list(scenarios.keys()).index(scenario_name)
                ax.scatter(dates[indices], np.abs(y_true[indices] - y_pred[indices]), 
                          label=scenario_name, alpha=0.6, s=30, 
                          color=colors[color_idx])
        
        ax.set_title(f'{col} - Absolute Errors by Scenario', fontweight='bold')
        ax.set_ylabel('Absolute Error')
        ax.set_xlabel('Day in Test Set')
        ax.legend(fontsize=8, loc='upper right')
        ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()


def plot_predictions_vs_actual_with_promos(
    test_data: pd.DataFrame,
    predictions_dict: Dict[str, npt.NDArray],
    target_cols: List[str],

) -> None:
    """
    Plot predictions vs actual values with promotional period shading.

    Uses Plotly for interactive visualization with promotional period backgrounds.

    Args:
        test_data: DataFrame with target values and 'promo_a', 'promo_b' columns
        predictions_dict: Dict[product] -> predictions array
        target_cols: List of target column names

    Example:
        >>> plot_predictions_vs_actual_with_promos(test_data, preds, cols)
    """
    from plotly.subplots import make_subplots
    import plotly.graph_objects as go
    
    dates = test_data.index
    date_range = np.arange(len(test_data))
    
    fig = make_subplots(
        rows=len(target_cols), cols=1,
        subplot_titles=[f'{col}' for col in target_cols],
        shared_xaxes=False,
        vertical_spacing=0.12,
        specs=[[{"secondary_y": False}] for _ in target_cols]
    )
    
    for idx, col in enumerate(target_cols, 1):
        y_true = test_data[col].values
        y_pred = predictions_dict[col]
        
        # Calculate metrics
        rmse = np.sqrt(np.mean((y_true - y_pred) ** 2))
        mae = np.mean(np.abs(y_true - y_pred))
        
        # Add actual values
        fig.add_trace(
            go.Scatter(
                x=test_data.index,
                  y=y_true,
                mode='lines+markers',
                name='Actual',
                line=dict(color='darkblue', width=2),
                marker=dict(size=4, symbol='circle'),
                opacity=0.7,
                legendgroup='actual',
                showlegend=(idx == 1)
            ),
            row=idx, col=1
        )
        
        # Add predicted values
        fig.add_trace(
            go.Scatter(
                x=test_data.index,
                  y=y_pred,
                mode='lines+markers',
                name='Predicted',
                line=dict(color='orangered', width=2, dash='dash'),
                marker=dict(size=4, symbol='square'),
                opacity=0.7,
                legendgroup='predicted',
                showlegend=(idx == 1)
            ),
            row=idx, col=1
        )
        
        # Add promo shading
        promo_a_mask = test_data['promo_a'] > 0
        promo_a_indices = np.where(promo_a_mask)[0]
        if len(promo_a_indices) > 0:
            fig.add_vrect(
                x0=promo_a_indices[0], x1=promo_a_indices[-1],
                fillcolor='blue', opacity=0.1,
                layer='below', line_width=0,
                row=idx, col=1,
                annotation_text='Promo A' if idx == 1 else '',
                annotation_position='top right'
            )
        
        promo_b_mask = test_data['promo_b'] > 0
        promo_b_indices = np.where(promo_b_mask)[0]
        if len(promo_b_indices) > 0:
            fig.add_vrect(
                x0=promo_b_indices[0], x1=promo_b_indices[-1],
                fillcolor='red', opacity=0.1,
                layer='below', line_width=0,
                row=idx, col=1
            )
        
        fig.update_yaxes(title_text='Demand', row=idx, col=1)
        fig.update_xaxes(title_text='Day in Test Set' if idx == len(target_cols) else '', 
                        row=idx, col=1)
    
    fig.update_layout(
        title_text='Predictions vs Actual Values Over Time',
        height=1000,
        hovermode='x unified',
        template='plotly_white',
        font=dict(size=11),
        showlegend=True,
        legend=dict(x=0.02, y=0.98,
                   bgcolor='rgba(255, 255, 255, 0.8)',
                   bordercolor='gray', borderwidth=1)
    )
    
    fig.show()


def plot_sign_agreement_results(
    sign_agreement_results: Dict,
    shap_interaction_values: npt.NDArray[np.floating],
) -> None:
    """
    Visualize sign agreement metric results and SHAP interaction distribution.

    Creates bar chart of agreement scores and histogram of SHAP values vs ground truth.

    Args:
        sign_agreement_results: Dict with keys like 'product_a_demand' containing:
            - 'sign_agreement': agreement score (0-1)
            - 'interaction_pair': name of interaction pair
            - 'ground_truth': ground truth interaction value
            - 'mean_shap_value': mean SHAP interaction value
            - 'num_instances': number of instances analyzed
        shap_interaction_values: Array of SHAP interaction values for all instances

    Example:
        >>> plot_sign_agreement_results(results, shap_values)
    """
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Plot 1: Sign Agreement Metric
    products = list(sign_agreement_results.keys())
    agreement_scores = [sign_agreement_results[p]['sign_agreement'] 
                       for p in products]
    
    ax = axes[0]
    colors_bars = ['#2ecc71' if s > 0.7 else '#f39c12' if s > 0.5 else '#e74c3c' 
                   for s in agreement_scores]
    bars = ax.barh(products, agreement_scores, color=colors_bars, 
                   alpha=0.7, edgecolor='black')
    ax.set_xlabel('Sign Agreement Score', fontsize=11, fontweight='bold')
    ax.set_title('Interaction Sign Agreement Metric', fontsize=12, fontweight='bold')
    ax.set_xlim([0, 1.0])
    
    for i, (bar, score) in enumerate(zip(bars, agreement_scores)):
        ax.text(score + 0.02, bar.get_y() + bar.get_height()/2., 
                f'{score:.1%}', va='center', fontweight='bold', fontsize=10)
    
    ax.axvline(x=0.5, color='red', linestyle='--', alpha=0.5, label='Random chance')
    ax.axvline(x=0.8, color='green', linestyle='--', alpha=0.5, label='Good agreement')
    ax.legend(loc='lower right', fontsize=9)
    ax.grid(True, alpha=0.3, axis='x')
    
    # Plot 2: Distribution of SHAP values vs Ground Truth
    ax = axes[1]
    product = list(sign_agreement_results.keys())[0]
    result = sign_agreement_results[product]
    
    ax.hist(shap_interaction_values, bins=20, alpha=0.7, 
            color='steelblue', edgecolor='black', label='SHAP-IQ Values')
    
    gt = result['ground_truth']
    mean_shap = np.mean(shap_interaction_values)
    ax.axvline(x=gt, color='red', linestyle='--', linewidth=2, 
              label=f'Ground Truth ({gt})')
    ax.axvline(x=mean_shap, color='green', linestyle='--', linewidth=2, 
              label=f'Mean SHAP ({mean_shap:.4f})')
    
    ax.set_xlabel(f'{result["interaction_pair"]} Interaction Value', 
                 fontsize=11, fontweight='bold')
    ax.set_ylabel('Frequency', fontsize=11, fontweight='bold')
    ax.set_title(f'Distribution of {result["interaction_pair"]} Interactions\n(Product A)', 
                fontsize=12, fontweight='bold')
    ax.legend(loc='upper right', fontsize=9)
    ax.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.show()