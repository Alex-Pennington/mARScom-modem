# SPDX-License-Identifier: GPL-3.0-or-later
from itertools import product
from unittest import TestCase

import numpy as np

import couple604ix as x


class Coupled(TestCase):
    def test_every_mask(self):
        a = [1, 3, 8, -7, 9, 3]
        b = [0, 1, 6, 2, 3, 9]
        slots = [0, 1, 0, 2, 2, 1]
        for mask in product((-1, 1), repeat=6):
            chosen = x.choose(mask, a, b, slots)
            self.assertEqual(chosen, [chosen[[0, 1, 3][k]] for k in slots])

            def score(flags):
                return sum(s*(v if keep else u) for s, u, v, keep in zip(mask, a, b, flags))
            self.assertEqual(score(chosen), max(score([flags[k] for k in slots])
                                                for flags in product((False, True), repeat=3)))

    def test_tie_and_large_integers(self):
        n = 2**95
        self.assertEqual(x.choose([1, -1], [n, n], [n+2, n+2], [0, 0]), [False]*2)
        self.assertEqual(x.choose([1, -1], [n, n], [n+2, n+1], [0, 0]), [True]*2)

    def test_wire(self):
        a = [0]*80
        b = [0]*80
        b[0] = 1
        self.assertEqual(np.flatnonzero(x.choose([1]*80, a, b)).tolist(), [0, 51])

    def test_wrong_inputs(self):
        for m, slots in [([1, 1], [0, 1]), ([0, 1], [0, 0]), ([1], [0, 0])]:
            with self.assertRaises(ValueError):
                x.choose(m, [1, 2], [3, 4], slots)

    def test_alignment_and_ties(self):
        rows = [(1, 1)]*204+[(0, 1)]*1332
        paths = [(k, []) for k in range(204, 1536)]
        for p, result in [(paths[:-1], rows[204:]), (paths[::-1], rows[204:]),
                          (paths, [(0, 2)]*1332), (paths, rows[205:])]:
            with self.assertRaises(ValueError):
                x.audit(1, rows, p, result)
