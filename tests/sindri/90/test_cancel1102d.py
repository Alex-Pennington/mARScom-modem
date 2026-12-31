# SPDX-License-Identifier: GPL-3.0-or-later
from itertools import product
from unittest import TestCase

import cancel1102d as d


class Terminal(TestCase):
    def test_backward_against_direct_convolution(self):
        # Independent forward evaluation, no state carried in the test.
        for cost in [[(1, 1)]*10, [(1, 0), (0, 1), (1, 2), (0, 0)]*2, [(0, 0)]*6]:
            def score(x):
                return sum(c * (sum(x[j-k] for k in range(min(j+1, 7))
                                    if mask & (64 >> k)) % 2)
                           for j, pair in enumerate(cost) for c, mask in zip(pair, (91, 121)))

            for i, (amount, flips) in enumerate(d.minima(cost)):
                expected = min(score((0,)*i+(1,)+suffix)
                               for suffix in product((0, 1), repeat=len(cost)-i-1))
                self.assertEqual(flips[0], i)
                self.assertEqual(amount, expected)
                self.assertEqual(score([int(j in flips) for j in range(len(cost))]), expected)

    def test_support(self):
        pos = [((2*i,), (2*i+1,)) for i in range(10)]
        self.assertEqual(len(d.moved(pos, (0,))), 10)
        self.assertEqual(d.moved(pos, (9,)), [18, 19])
        for changes in [(1, 1), (-1,), (10,)]:
            with self.assertRaises(ValueError):
                d.moved(pos, changes)

    def test_unknown_or_missing(self):
        with self.assertRaises(ValueError):
            d.verify({})
        self.assertEqual(len(d.CASES), len(d.EXPECTED))
