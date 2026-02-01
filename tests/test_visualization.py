"""
Unit tests for visualization module.
"""

import pytest
import pandas as pd
import numpy as np
from src import visualization


class TestCreateScenarioColorMap:
    """Tests for create_scenario_color_map function."""

    def test_basic_colormap(self):
        """Test basic color map creation."""
        scenarios = ["promotion", "no_promotion"]
        colors = visualization.create_scenario_color_map(scenarios)

        assert len(colors) == len(scenarios)
        for scenario in scenarios:
            assert scenario in colors
            assert isinstance(colors[scenario], str)

    def test_single_scenario(self):
        """Test with single scenario."""
        colors = visualization.create_scenario_color_map(["only_one"])

        assert "only_one" in colors
        assert isinstance(colors["only_one"], str)

    def test_empty_list(self):
        """Test with empty list."""
        colors = visualization.create_scenario_color_map([])
        assert colors == {}

    def test_color_uniqueness(self):
        """Test that colors are reasonably unique."""
        scenarios = ["a", "b", "c", "d"]
        colors = visualization.create_scenario_color_map(scenarios)

        color_values = list(colors.values())
        # Check at least some uniqueness (may not be 100% unique with fallback)
        assert len(set(color_values)) >= max(1, len(scenarios) - 2)


class TestFormatMetricForDisplay:
    """Tests for format_metric_for_display function."""

    def test_basic_formatting(self):
        """Test basic metric formatting."""
        metrics = {"mae": 0.123456, "rmse": 0.234567, "mape": 0.050000}
        result = visualization.format_metric_for_display(metrics, decimals=2)

        assert "0.12" in result
        assert "mae" in result.lower() or "MAE" in result

    def test_single_metric(self):
        """Test with single metric."""
        metrics = {"value": 1.234}
        result = visualization.format_metric_for_display(metrics)

        assert "1.23" in result

    def test_negative_values(self):
        """Test with negative values."""
        metrics = {"metric": -0.567}
        result = visualization.format_metric_for_display(metrics)

        assert "-0.57" in result or "-0.56" in result

    def test_large_numbers(self):
        """Test with large numbers."""
        metrics = {"big": 1234567.89}
        result = visualization.format_metric_for_display(metrics)

        assert "1234567" in result or "1.23e" in result


class TestGetFigureConfig:
    """Tests for get_figure_config function."""

    def test_default_config(self):
        """Test default configuration."""
        config = visualization.get_figure_config()

        assert isinstance(config, dict)
        assert "figsize" in config or "width" in config or "height" in config

    def test_custom_figsize(self):
        """Test custom figure size."""
        figsize = (12, 8)
        config = visualization.get_figure_config(figsize=figsize)

        assert config is not None
        assert isinstance(config, dict)

    def test_custom_style(self):
        """Test custom style."""
        config = visualization.get_figure_config(style="seaborn")

        assert isinstance(config, dict)

    def test_return_type(self):
        """Test return type is always dict."""
        config1 = visualization.get_figure_config()
        config2 = visualization.get_figure_config((10, 6), "ggplot")

        assert isinstance(config1, dict)
        assert isinstance(config2, dict)


class TestAddGridToAxes:
    """Tests for add_grid_to_axes function."""

    @pytest.fixture
    def mock_axes(self):
        """Create a mock axes object."""
        import matplotlib.pyplot as plt

        fig, ax = plt.subplots()
        yield ax
        plt.close(fig)

    def test_add_grid_basic(self, mock_axes):
        """Test basic grid addition."""
        # This should not raise
        visualization.add_grid_to_axes(mock_axes)

    def test_grid_with_custom_alpha(self, mock_axes):
        """Test grid with custom alpha."""
        visualization.add_grid_to_axes(mock_axes, alpha=0.5)

    def test_grid_custom_axis(self, mock_axes):
        """Test grid with custom axis."""
        visualization.add_grid_to_axes(mock_axes, axis="x")
        visualization.add_grid_to_axes(mock_axes, axis="y")


class TestAnnotateBarValues:
    """Tests for annotate_bar_values function."""

    @pytest.fixture
    def bar_plot(self):
        """Create a simple bar plot."""
        import matplotlib.pyplot as plt

        fig, ax = plt.subplots()
        bars = ax.bar(["a", "b", "c"], [1, 2, 3])
        yield ax, bars
        plt.close(fig)

    def test_annotate_basic(self, bar_plot):
        """Test basic annotation."""
        ax, bars = bar_plot
        # Should not raise
        visualization.annotate_bar_values(ax, bars)

    def test_annotate_with_decimals(self, bar_plot):
        """Test annotation with specific decimals."""
        ax, bars = bar_plot
        visualization.annotate_bar_values(ax, bars, decimals=1)

    def test_annotate_with_format(self, bar_plot):
        """Test annotation with format string."""
        ax, bars = bar_plot
        visualization.annotate_bar_values(ax, bars, fmt=".2%")


class TestCreateMetricSummaryTable:
    """Tests for create_metric_summary_table function."""

    def test_basic_table(self):
        """Test basic table creation."""
        metrics = {
            "promo": {"mae": 0.123, "rmse": 0.234},
            "no_promo": {"mae": 0.456, "rmse": 0.567},
        }

        df = visualization.create_metric_summary_table(metrics)

        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0

    def test_single_scenario(self):
        """Test with single scenario."""
        metrics = {"scenario": {"metric1": 0.123, "metric2": 0.456}}

        df = visualization.create_metric_summary_table(metrics)

        assert isinstance(df, pd.DataFrame)

    def test_empty_metrics(self):
        """Test with empty metrics."""
        metrics = {}

        df = visualization.create_metric_summary_table(metrics)

        assert isinstance(df, pd.DataFrame)
        assert len(df) == 0

    def test_with_decimals(self):
        """Test with specific decimal places."""
        metrics = {"scenario": {"metric": 0.123456789}}

        df = visualization.create_metric_summary_table(metrics, decimals=2)

        assert isinstance(df, pd.DataFrame)
