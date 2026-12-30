# SPDX-License-Identifier: GPL-3.0-or-later
from fractions import Fraction
from unittest import TestCase

import numpy as np

from interval604io import closed, endpoints, exclusions, mix
from test_depth604im import exhaustive


class Interval(TestCase):
    def test_exact_counts(self):
        for n in (6, 7, 8, 10):
            for values in ([0]*(2*n), [i % 7 - 3 for i in range(2*n)],
                           [(i-8)*2**155+i for i in range(2*n)]):
                scores = exhaustive(n, values)
                best, winner, count = closed(values)
                self.assertEqual((best, scores[winner], count),
                                 (max(scores), max(scores), scores.count(max(scores))))

    def test_joint_scale(self):
        a, b = endpoints([1.]*80, [-.125]*80)
        self.assertEqual(mix(a, b, Fraction(8, 9)), [0]*80)
        for w in (-1, 0.5, Fraction(11, 10)):
            with self.assertRaises(ValueError):
                mix(a, b, w)

    def test_same_rival(self):
        a, b = np.zeros((2, 80)), np.zeros((2, 80))
        a[:, 0], b[:, 1] = 1., 1.
        delta = np.eye(80)[:2]
        with self.assertRaises(ValueError):
            exclusions(delta, a, b, [False, False])
        self.assertEqual(exclusions(np.ones((1, 80)), a, b, [False, True]), 1)
