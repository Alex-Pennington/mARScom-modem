# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import numpy as np

import pair604jf as j


class Coupled(TestCase):
    def test_fixed(self):
        a = np.ones((1, 80))
        mask = j.cube.WIRE < 29
        x, y = j.endpoints((a, None, -a, a*2, mask), 0)
        self.assertEqual(x, np.where(mask, -1, 1).tolist())
        self.assertEqual(y, np.where(mask, 2, 1).tolist())

    def test_split(self):
        a = np.ones((1, 80))
        mask = j.cube.WIRE < 29
        mask[0] = False
        mask[np.flatnonzero(j.cube.WIRE == 30)[0]] = True
        with self.assertRaises(ValueError):
            j.endpoints((a, None, a, a, mask), 0)

    def test_cap(self):
        for n in range(2, 8):
            cap, count = j.requirement(n)
            self.assertEqual(n-1, cap)
            self.assertLess((count-1)*cap, 1536-n)
            self.assertGreaterEqual(count*cap, 1536-n)
        self.assertIsNone(j.requirement(1))
        self.assertEqual(j.requirement(6), (5, 306))
        with self.assertRaises(ValueError):
            j.requirement(8)

    def test_incomplete(self):
        with self.assertRaises(ValueError):
            j.confirm(None, 0, None, {})
