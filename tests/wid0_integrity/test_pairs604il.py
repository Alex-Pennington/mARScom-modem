# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import numpy as np
from pairs604il import counts, effects, encode, first_failure, mutate, negatives, unpack


class Pairs(TestCase):
    def test_grid(self):
        rows = [['Obs', '4', str(i), '0', '1', str(i % 2)] + ['0x1p-3', '-0x1p0']*4
                for i in range(40)]
        z, used = unpack(rows, 4)
        self.assertTrue((z == .125-1j).all())
        self.assertEqual(used.sum(), 20)
        for invalid in ([], rows[1:], rows[::-1], rows[:1]*40,
                        [rows[0][:-1]+['nan']]+rows[1:]):
            with self.assertRaises(ValueError):
                unpack(invalid, 4)
        with self.assertRaises(ValueError):
            unpack(rows, 3)

    def test_linearity(self):
        label = 0xa123456789
        original = encode([label])[0]
        for j, group in enumerate(effects()):
            np.testing.assert_array_equal(mutate(original, group),
                                          encode([label ^ (1 << (39-j))])[0])
        np.testing.assert_array_equal(original, encode([label])[0])
        for bad in [[(-1, 1)], [(0, 4)], [(2, 1), (2, 2)]]:
            with self.assertRaises(ValueError):
                mutate(original, bad)

    def test_shared_interventions(self):
        seen = set()
        def fail(changes):
            self.assertNotIn(changes, seen)
            seen.add(changes)
            return True
        self.assertEqual(counts(fail, False, 2), ((45,)*6, 233, 233))

    def test_order_and_cancellation(self):
        f = lambda changes: len(changes) >= 3
        self.assertEqual(first_failure(f, False, 2), (3, 120))
        g = lambda changes: len(changes) == 2
        self.assertEqual(negatives(g, False), tuple(range(40)))
        with self.assertRaises(ValueError):
            first_failure(g, False, 2)
