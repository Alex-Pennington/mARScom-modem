# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import extend604js as e


class Extensions(TestCase):
    def test_distinct_sets(self):
        a, b = tuple(range(6)), tuple(range(1, 7))
        self.assertEqual(e.proposals([a, b], range(7)), [tuple(range(7))])
        self.assertEqual(len(e.proposals([a, b], range(8))), 3)
        for old in [[a, a], [a[:-1]], [b[::-1]], [(1,)*6]]:
            with self.assertRaises(ValueError):
                e.proposals(old, range(8))
        with self.assertRaises(ValueError):
            e.proposals([b], range(6))

    def test_release(self):
        mask = ~e.np.isin(e.q.cube.WIRE, e.s.DIGITS[1:])
        prior = (None,)*4+(mask,)
        result = e.add23(prior)
        self.assertEqual(mask.sum(), 64)
        self.assertEqual(result[-1].sum(), 66)
        self.assertEqual(set(e.q.cube.WIRE[mask ^ result[-1]]), {23})
        with self.assertRaises(ValueError):
            e.add23(result)

    def test_witness_inventory(self):
        w = [0]*40
        rows = [(1, w), (2, None)]
        self.assertEqual(e.check([1, 2], rows), {1: w})
        for bad in [rows[:1], rows[:1]*2, [(1, w[:-1]), rows[1]], [(1, [-1]*40), rows[1]]]:
            with self.assertRaises(ValueError):
                e.check([1, 2], bad)
