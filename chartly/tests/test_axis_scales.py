"""Regression tests for axis-scale selection."""

import matplotlib.pyplot as plt
import pytest

from ..base import Plot
from ..chartly import Chart
from ..charts import Histogram


@pytest.fixture
def histogram_axes(monkeypatch):
    """Yield independent target and current histogram axes; close the figure."""
    figure, (target, other) = plt.subplots(1, 2)
    monkeypatch.setattr(Plot, "_fig", figure)
    monkeypatch.setattr(Plot, "_ax", target)
    try:
        plt.sca(other)
        yield target, other
    finally:
        plt.close(figure)


def draw_histogram(target, labels):
    """Render deterministic values with the supplied axis labels."""
    histogram = Histogram(
        {"data": [1, 2, 4, 8], "axes_labels": labels, "display": False}
    )
    histogram.ax = target
    histogram()


@pytest.mark.parametrize(
    "labels, xscale, yscale, base",
    [
        ({"scale": "semilogx"}, "log", "linear", 10),
        ({"scale": "semilogy", "base": 2}, "linear", "log", 2),
        ({"scale": "loglog", "base": 2}, "log", "log", 2),
    ],
)
def test_histogram_sets_scale_on_target_axes(
    histogram_axes, labels, xscale, yscale, base
):
    """Check selected axes and base without changing pyplot's current axes."""
    target, other = histogram_axes
    draw_histogram(target, labels)

    assert (target.get_xscale(), target.get_yscale()) == (xscale, yscale)
    assert (other.get_xscale(), other.get_yscale()) == ("linear", "linear")
    if xscale == "log":
        assert target.xaxis.get_transform().transform([base])[0] == pytest.approx(1)
    if yscale == "log":
        assert target.yaxis.get_transform().transform([base])[0] == pytest.approx(1)


@pytest.mark.parametrize("labels", [{}, {"scale": "linear"}, {"scale": "semilog"}])
def test_histogram_preserves_existing_scale(histogram_axes, labels):
    """Leave both subplots unchanged unless an exact log mode is requested."""
    target, other = histogram_axes
    target.set_xscale("log", base=2)
    draw_histogram(target, labels)

    assert (target.get_xscale(), target.get_yscale()) == ("log", "linear")
    assert target.xaxis.get_transform().transform([2])[0] == pytest.approx(1)
    assert (other.get_xscale(), other.get_yscale()) == ("linear", "linear")


def test_chart_keeps_independent_subplot_scales():
    """Use log x for one histogram without setting the other histogram's axes."""
    chart = Chart({"share_axes": False, "show": False})
    chart.add_subplot("histogram", [1, 2, 4, 8], axes_labels={"scale": "semilogx"})
    chart.add_subplot("histogram", [1, 2, 4, 8])

    chart.render()

    target, other = chart.last_fig.axes
    assert (target.get_xscale(), target.get_yscale()) == ("log", "linear")
    assert (other.get_xscale(), other.get_yscale()) == ("linear", "linear")
