"""Regression test for rendering labeled boxplots."""

import matplotlib.pyplot as plt

from ..chartly import Chart


def test_boxplot_preserves_dataset_labels():
    """Render two labeled datasets through Chart's public interface."""
    chart = Chart({"show": False})
    chart.add_subplot(
        "boxplot", [[1, 2, 3], [4, 5, 6]], customs={"boxlabels": ["One", "Two"]}
    )
    chart.render()

    try:
        assert [
            tick.get_text() for tick in chart.last_fig.axes[0].get_xticklabels()
        ] == [
            "One",
            "Two",
        ]
    finally:
        plt.close(chart.last_fig)
