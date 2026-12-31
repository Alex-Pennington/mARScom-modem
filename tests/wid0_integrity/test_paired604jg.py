# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import numpy as np

import paired604jg as g


class Masks(TestCase):
    def setUp(self):
        a = np.ones((2, 80))
        self.views = a, None, a, -a, g.j.cube.WIRE < 29

    def test_paired(self):
        for k in range(1, 13):
            row = g.select(self.views, 1, k)
            self.assertTrue(g.valid(self.views, 1, row))
            np.testing.assert_array_equal(row, g.select(self.views, 1, k))

    def test_split(self):
        row = np.ones(80)
        row[0] = -1
        self.assertFalse(g.valid(self.views, 0, row))
        row[51] = -1
        self.assertTrue(g.valid(self.views, 0, row))

    def test_frozen(self):
        row = np.ones(80)
        row[g.j.cube.WIRE == 39] = -1
        self.assertFalse(g.valid(self.views, 0, row))

    def test_missing(self):
        with self.assertRaises(ValueError):
            g.check([])
        with self.assertRaises(ValueError):
            g.allocate(0, {}, self.views, {}, None)
