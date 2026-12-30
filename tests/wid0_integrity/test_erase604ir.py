# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import numpy as np
from erase604ir import choose, erase, stability


class Erasure(TestCase):
    def test_wire_pairs(self):
        source = np.arange(1, 81, dtype=float)
        rows = erase(source)
        self.assertEqual(rows.shape, (40, 80))
        for i, row in enumerate(rows):
            expected = source.copy()
            expected[(np.array([2*i, 2*i+1])*51) % 80] = 0
            np.testing.assert_array_equal(row, expected)

    def test_first_two_and_ambiguous(self):
        words = [(5, 1), (9, 1), (9, 1), (5, 1)] + [(6, 1)]*1532
        self.assertEqual(choose(words, 5), [(0, 5), (3, 5), (4, 6), (5, 6)])
        with self.assertRaises(ValueError):
            choose(words, 6)

    def test_ties_fail(self):
        rows = [(1, 1)]*38+[(1, 2), (2, 1)]
        self.assertEqual(stability(rows, 1), (38, 1))
        with self.assertRaises(ValueError):
            stability(rows[:-1], 1)
