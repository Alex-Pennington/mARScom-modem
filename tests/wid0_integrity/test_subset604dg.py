# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from itertools import combinations
from subset604dg import bounds, direct, np


class TestSubsets(unittest.TestCase):
    def test_small_exhaustive(self):
        rng = np.random.default_rng(604)
        e = rng.uniform(.1, 3, (7, 3))
        m = rng.random((2, 7, 3))*e
        for k in range(2, 7):
            any_set, run = bounds(m, e, k)
            for s, result in [(combinations(range(7), k), any_set),
                              ([range(i, i+k) for i in range(8-k)], run)]:
                v = [direct(m, e, subset) for subset in s]
                self.assertEqual(result[:3], (len(v), sum(x < 0 for x in v), 0))
                self.assertAlmostEqual(result[3], min(v))

    def test_ties(self):
        m = np.ones((2, 5, 3))
        self.assertEqual(list(bounds(m, m[0], 2)), [(10, 0, 10, 0.), (4, 0, 4, 0.)])
