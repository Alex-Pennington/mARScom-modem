# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
import numpy as np

import companion604iv as c


class Companion(unittest.TestCase):
    def test_slow(self):
        rng = np.random.default_rng(4321)
        a, b = rng.integers(-4, 5, (2, 3, 80))/8
        words = [0, 1, 0xaa5531766e, (1 << 40)-1]
        table, scale = c.totals(a, b)
        for mask, actual in zip(c.signs(words), c.score(words, table), strict=True):
            totals = np.zeros(4)
            order = sorted(range(80), key=lambda i: i*11 % 80)
            for x, y in zip(a*mask, b*mask, strict=True):
                for i, j in enumerate(order):
                    k = order[i ^ 1]
                    other = x[j] if x[k] > y[k] else y[j] if x[k] < y[k] else (x[j]+y[j])/2
                    totals += [x[j], y[j], (x[j]+y[j])/2, other]
            self.assertEqual(list(actual), list(2*scale*totals))

    def test_half_on_tie(self):
        a = np.zeros((1, 80))
        b = a.copy()
        b[0, 0] = 1
        table, scale = c.totals(a, b)
        self.assertEqual(list(table[0, 0]), [0, 2, 1, 1])

    def test_identical(self):
        a = np.arange(160).reshape(2, 80)
        table, _ = c.totals(a, a)
        self.assertTrue((table == table[..., :1]).all())

    def test_leader_tie(self):
        self.assertEqual(c.summarize([1, 2, 3], np.array([[8], [8], [6]]), 1), ((1, (0, 2)),))

    def test_invalid(self):
        a = np.zeros((1, 80))
        for b in [a[:0], a[:, :79], a+np.nan]:
            with self.assertRaises(ValueError):
                c.totals(a, b)
        for words in [[], [1, 1], [-1], [1 << 40]]:
            with self.assertRaises(ValueError):
                c.score(words, None)
