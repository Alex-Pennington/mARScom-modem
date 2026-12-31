# SPDX-License-Identifier: GPL-3.0-or-later
from itertools import product
from unittest import TestCase

import numpy as np

from cube604it import DEN, WIRE, combine, favorable, lower, prove, signs, solve, verify


class Cube(TestCase):
    def test_exact_digit_bound(self):
        rng = np.random.default_rng(60420)
        slots = np.array([3, 1, 2, 0, 1, 2, 0, 3])
        for _ in range(10):
            a, b, d = rng.integers(-20, 21, size=(3, 8)).tolist()
            scores = [sum(x*y for x, y in zip(combine(a, b, t, slots), d))
                      for t in product((0, DEN), repeat=4)]
            self.assertEqual(min(scores), lower(a, b, d, slots)*DEN)
        self.assertEqual(WIRE.tolist().count(0), 2)

    def test_shared_weight_matters(self):
        a, b, d = [4, -3], [-3, 4], [1, 1]
        self.assertEqual(lower(a, b, d, [0, 0]), 1)
        self.assertEqual(lower(a, b, d, [0, 1]), -6)
        with self.assertRaises(ValueError):
            combine(a, b, [DEN+1], [0, 0])

    def test_dual(self):
        delta = np.array([[2, 0], [0, 2]])
        self.assertTrue(prove([3, -1], [-1, 3], delta, [1, 1], [0, 0]))
        self.assertFalse(prove([1, -1], [-1, 1], delta, [1, 1], [0, 0]))
        with self.assertRaises(ValueError):
            prove([3, -1], [-1, 3], delta, [1, -2], [0, 0])

    def test_winners_and_forgery(self):
        a, b = signs([0, 13]).tolist()
        self.assertEqual(favorable(0, a, b), a)
        self.assertEqual(verify(0, a, b, solve(0, [13], a, b)), 'unique')
        self.assertEqual(verify(0, b, b, solve(0, [13], b, b)), 'single')
        with self.assertRaises(ValueError):
            verify(0, a, b, ('single', [13], [1]))
        with self.assertRaises(ValueError):
            verify(0, a, b, ('unique', [], [DEN]*40))
