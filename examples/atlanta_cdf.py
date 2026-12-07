"""Compare Chartly and Matplotlib empirical CDFs for dated temperature data."""

import argparse
import csv
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from chartly import Chart


def read_temperatures(path, year=1979):
    """Select a calendar year by timestamp; discard missing DB observations."""
    values = []
    with Path(path).open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            if datetime.fromisoformat(row["date"]).year != year:
                continue
            value = float(row["DB"]) if row["DB"].strip() else np.nan
            if np.isfinite(value):
                values.append(value)
    if not values:
        raise ValueError(f"No finite DB observations for {year}")
    return np.asarray(values)


def comparison(values, output):
    """Render both interfaces and verify their cumulative probabilities agree."""
    title = "Empirical CDF of hourly dry-bulb temperatures: Atlanta, 1979"
    chart = Chart({"super_title": title, "show": False})
    chart.add_subplot(
        "cdf",
        values,
        customs={"color": "red"},
        axes_labels={
            "linelabel": "1979",
            "xlabel": "Dry-bulb temperature (°F)",
            "ylabel": "Cumulative proportion",
        },
    )
    chart.render()
    chart_figure = chart._last_fig  # pylint: disable=protected-access
    chart_figure.savefig(output / "atlanta-cdf-chartly.png", dpi=150)

    # Each distinct temperature receives the proportion of observations <= it.
    x, counts = np.unique(values, return_counts=True)
    y = np.cumsum(counts) / values.size
    figure, axis = plt.subplots(figsize=(20, 8))
    axis.step(x, y, where="post", color="red", label="1979")
    for probability in (0.1, 0.5, 0.9):
        axis.axhline(probability, color="black", linewidth=1, linestyle="dashed")
    axis.set(
        xlabel="Dry-bulb temperature (°F)",
        ylabel="Cumulative proportion",
        ylim=(0, 1),
    )
    axis.legend()
    figure.suptitle(title)
    figure.savefig(output / "atlanta-cdf-matplotlib.png", dpi=150)
    actual = chart_figure.axes[0].lines[0]
    np.testing.assert_array_equal(actual.get_xdata(), x)
    np.testing.assert_allclose(actual.get_ydata(), y)
    plt.close(figure)
    plt.close(chart_figure)
    return values.size


def main():
    """Read a CSV and save matching figures without requiring a display."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "csv",
        nargs="?",
        type=Path,
        default=Path(__file__).parent / "data/atlanta-1979.csv",
        help="CSV with ISO dates and DB temperatures in degrees Fahrenheit",
    )
    parser.add_argument("--output", type=Path, default=Path("."))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    count = comparison(read_temperatures(args.csv), args.output)
    print(f"Validated matching empirical CDFs for {count} finite observations.")


if __name__ == "__main__":
    main()
