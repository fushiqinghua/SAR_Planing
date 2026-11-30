"""Deterministic checks of the shared representative/paired aggregation logic."""
import unittest
from plot_g13a_g14a import representative, relative_gain, two_seed_median


class ComparisonTests(unittest.TestCase):
    def test_representative_and_tie(self):
        rows=[dict(repetition=2,J=2.,Pd=.8),dict(repetition=0,J=2.,Pd=.7),
              dict(repetition=1,J=2.,Pd=.6)]
        self.assertEqual(representative(rows)["repetition"],1)
        self.assertEqual(representative(rows)["Pd"],.6)
        with self.assertRaises(ValueError):representative(rows[:2])

    def test_signed_gain_and_zero(self):
        self.assertAlmostEqual(relative_gain(10,8),.2)
        self.assertAlmostEqual(relative_gain(10,11),-.1)
        self.assertEqual(relative_gain(10,10),0.)
        with self.assertRaises(ValueError):relative_gain(0,0)

    def test_two_seed_date(self):
        self.assertAlmostEqual(two_seed_median([dict(seed=1,gain=.02),dict(seed=2,gain=-.01)]),.005)
        with self.assertRaises(ValueError):two_seed_median([dict(seed=1,gain=.02),dict(seed=1,gain=.03)])
