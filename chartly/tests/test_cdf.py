"""Regression tests for empirical cumulative probabilities."""

import unittest

import numpy as np

from ..chartly import Chart


class TestEmpiricalCDF(unittest.TestCase):
    """Check probabilities, ties, units and invalid samples through Chart."""

    @staticmethod
    def render(values):
        """Return the rendered CDF line."""
        chart = Chart({"show": False})
        chart.add_subplot("cdf", values)
        chart.render()
        return chart._last_fig.axes[0].lines[0]  # pylint: disable=protected-access

    def test_counts_observations_not_temperature_magnitudes(self):
        """Positive, negative and zero-sum samples have the same ranks."""
        for values in ([1, 2, 3], [-1, 0, 2], [-1, 0, 1]):
            with self.subTest(values=values):
                line = self.render(values)
                np.testing.assert_allclose(line.get_ydata(), [1 / 3, 2 / 3, 1])
                self.assertEqual(line.get_drawstyle(), "steps-post")

    def test_ties_jump_by_their_frequency(self):
        """Repeated observations form one jump at their shared value."""
        line = self.render([2, 1, 1, 3])
        np.testing.assert_array_equal(line.get_xdata(), [1, 2, 3])
        np.testing.assert_allclose(line.get_ydata(), [0.5, 0.75, 1])

    def test_temperature_unit_conversion_preserves_probabilities(self):
        """Changing the zero point and scale must not change a CDF's ranks."""
        celsius = np.array([-10, 0, 0, 20])
        fahrenheit = celsius * 1.8 + 32
        np.testing.assert_array_equal(
            self.render(celsius).get_ydata(), self.render(fahrenheit).get_ydata()
        )

    def test_single_and_constant_samples(self):
        """All mass lies at the single observed value."""
        for values in ([0], [0, 0, 0]):
            line = self.render(values)
            np.testing.assert_array_equal(line.get_xdata(), [0])
            np.testing.assert_array_equal(line.get_ydata(), [1])

    def test_invalid_samples_raise(self):
        """Reject ambiguous shapes and missing/infinite observations explicitly."""
        for values in ([], [[1, 2]], [1, np.nan], [1, np.inf]):
            with self.subTest(values=values), self.assertRaises(ValueError):
                self.render(values)
