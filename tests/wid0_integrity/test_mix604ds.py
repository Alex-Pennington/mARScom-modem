# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from mix604ds import normalize, bounds, np


class TestMix(unittest.TestCase):
    def test_feasible(self):
        low, high, a, b = bounds(np.array([[.6, .6], [1, 0], [0, 1]]), 0)
        self.assertAlmostEqual(low, .4)
        self.assertAlmostEqual(high, .6)
        self.assertEqual((a, b), (1, 2))

    def test_infeasible(self):
        for rows in [[[.4, .4], [1, 0], [0, 1]], [[0, 0], [0, 0]],
                     [[.3, .1], [.5, .6]]]:
            low, high, _, _ = bounds(np.array(rows), 0)
            self.assertGreater(low, high)

    def test_range(self):
        np.testing.assert_array_equal(normalize(np.array([[1, 3], [4, -5]])),
                                      [[0, 1], [1, 0]])
        with self.assertRaises(AssertionError):
            normalize(np.zeros((2, 2)))
