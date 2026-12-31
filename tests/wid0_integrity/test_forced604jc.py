# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import numpy as np

import forced604jc as f


class Floors(TestCase):
    def test_row_specific(self):
        words = [0, 1, 0x344311311]
        a, b = np.random.default_rng(421).normal(size=(2, 3, 80))
        mask = f.c.signs(words)
        result = f.adverse(words, a, b)
        np.testing.assert_array_equal(result*mask, np.minimum(a*mask, b*mask))
        with self.assertRaises(ValueError):
            f.adverse(words[::-1], a[:-1], b)

    def test_counts(self):
        self.assertEqual(f.forced([1, 1, 2, 2, 3], [(1, 1), (1, 1), (1, 1), (3, 1), (3, 1)]),
                         {1: 2, 3: 1})
        for invalid in ([(1, 2)], [], [(1, 1), (2, 1)]):
            with self.assertRaises(ValueError):
                f.forced([1], invalid)

    def test_minimum_diversity(self):
        for n in range(2, 60):
            for cap in range(2, n+1):
                count, deficit = f.capacity(n, cap, 3)
                self.assertGreaterEqual(count*(cap-1), n-cap)
                self.assertLess((count-1)*(cap-1), n-cap)
                self.assertEqual(deficit, max(0, n-cap-3*(cap-1)))
        with self.assertRaises(ValueError):
            f.capacity(12, 1, 10)
