"""Regression tests for histogram axis labeling and scaling."""

import matplotlib.pyplot as plt
import pytest
from chartly.datafiller_compat import Plot


@pytest.fixture
def histogram():
    """Return a plot and a separate subplot that is current in pyplot."""
    figure, (target, other) = plt.subplots(1, 2)
    try:
        plt.sca(other)
        labels = {
            "title": "Histogram",
            "xlabel": "Value",
            "ylabel": "Frequency",
            "show_legend": False,
        }
        args = {
            "ax": target,
            "fig": figure,
            "data": [1, 2, 4, 8],
            "axes_labels": labels,
        }
        yield Plot(args), other
    finally:
        plt.close(figure)


@pytest.mark.parametrize("labels", [{}, {"scale": "linear"}, {"scale": "semilog"}])
def test_histogram_preserves_existing_scale(histogram, labels):
    """Legacy, linear and partial mode names do not override an existing scale."""
    plot, other = histogram
    plot.ax.set_xscale("log", base=2)
    plot.axes_labels.update(labels)

    plot.plot_histogram()

    assert plot.ax.get_title() == "Histogram"
    assert plot.ax.get_xscale() == "log"
    assert plot.ax.xaxis.get_transform().transform([2])[0] == pytest.approx(1)
    assert plot.ax.get_yscale() == "linear"
    assert (other.get_xscale(), other.get_yscale()) == ("linear", "linear")


@pytest.mark.parametrize(
    "mode, labels, xscale, yscale, base",
    [
        ("semilogx", {}, "log", "linear", 10),
        ("semilogy", {"base": 2}, "linear", "log", 2),
        ("loglog", {"base": 2}, "log", "log", 2),
    ],
)
def test_histogram_scales_only_target_axes(
    histogram, mode, labels, xscale, yscale, base
):
    """Exact log modes change only the requested coordinates on the plot."""
    plot, other = histogram
    plot.axes_labels.update(labels, scale=mode)

    plot.plot_histogram()

    assert (plot.ax.get_xscale(), plot.ax.get_yscale()) == (xscale, yscale)
    assert (other.get_xscale(), other.get_yscale()) == ("linear", "linear")
    if xscale == "log":
        assert plot.ax.xaxis.get_transform().transform([base])[0] == pytest.approx(1)
    if yscale == "log":
        assert plot.ax.yaxis.get_transform().transform([base])[0] == pytest.approx(1)
