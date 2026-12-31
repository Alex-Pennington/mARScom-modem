# SPDX-License-Identifier: GPL-3.0-or-later
from fractions import Fraction
from unittest import TestCase

import prefix604jb as p


class Prefix(TestCase):
    def test_exact_sort(self):
        eps = Fraction(1, 2**80)
        self.assertEqual(p.order([1, 1, 1, 1], [1-2*eps, 1-eps, 1, 1-eps]), [1, 3, 0])
        with self.assertRaises(ValueError):
            p.order([1], [])

    def test_all_crossings(self):
        for n in (1, 8, 36, 38):
            for crossing in range(1, n+1):
                def pair(k):
                    return (k, crossing-1)
                self.assertEqual(p.bracket(n, pair(0), pair(n), pair),
                                 (crossing, pair(crossing-1), pair(crossing)))

    def test_falling_floor(self):
        self.assertEqual(p.bracket(8, (3, 8), (3, 0), lambda k: (3, 8-k)),
                         (6, (3, 3), (3, 2)))

    def test_inputs(self):
        for low, high in [((2, 1), (9, 0)), ((1, 7), (7, 7)), ((0, 5), (6, 1))]:
            with self.assertRaises(ValueError):
                p.bracket(4, low, high, lambda k: (8, 8))

    def test_other_rival_wins(self):
        rows = [(1, 1), (1, 1), (2, 1), (3, 1)]
        results = [(0, 1), (4, 1), (4, 1), (4, 1), (2, 1), (2, 1)]
        self.assertEqual(p.witness(0, 1, rows, results), (1, 0, 2))
        with self.assertRaises(ValueError):
            p.witness(0, 1, rows, results[:-1])
        with self.assertRaises(ValueError):
            p.witness(0, 1, rows, results[:-1]+[(2, 2)])
