# SPDX-License-Identifier: GPL-3.0-or-later
from fractions import Fraction
from unittest import TestCase

import numpy as np

import coherence604iz as z


class Agreement(TestCase):
    def test_pair(self):
        a = np.zeros((2, 80))
        a[:, 0], a[:, 51] = [4, -1], [1, -2]
        self.assertEqual(z.agreement(a), [Fraction(1, 2)]+[0]*39)
        self.assertEqual(z.agreement(-8*a), z.agreement(a))
        b = abs(a)
        mask, ties = z.choose(a, b)
        self.assertEqual((np.flatnonzero(mask).tolist(), ties), ([0], 39))

    def test_exact_not_rounded(self):
        a = np.ones((2, 80))
        b = a.copy()
        a[0, 0] = -2.**-60
        self.assertEqual(float(z.agreement(a)[0]), 1.)
        self.assertTrue(z.choose(a, b)[0][0])

    def test_tie_and_invalid(self):
        a = np.zeros((2, 80))
        self.assertFalse(z.choose(a, a)[0].any())
        for b in [a[:1], a+np.nan]:
            with self.assertRaises(ValueError):
                z.choose(a, b)

    def test_paired_counts(self):
        old = [(1, 1)]*1000+[(3, 1)]*536
        new = [(3, 1)]*900+[(1, 1)]*636
        self.assertEqual(z.analyze(old, new, 1), (1000, 536, 900, 636, 2, 900, 38, 1, False))

    def test_tied_leaders_and_absent_truth(self):
        rows = [(1, 1), (3, 1)]*768
        self.assertEqual(z.analyze(rows, rows, 0), (0, 0, 0, 0, 3, 768, None, None, False))
