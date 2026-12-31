# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import numpy as np
import omit604iw as o


class Omit(unittest.TestCase):
    def test_direct(self):
        d = np.array([[1, 2, -4, 1], [0, 0, 0, 1], [-2, 1, 2, 0]], object)
        results = {}
        for a in range(4):
            for b in range(a+1, 5):
                if b-a == 4:
                    continue
                v = [sum(x[:a])+sum(x[b:]) for x in d]
                results[a, b] = 1+sum(x < 0 for x in v), 1+v.count(0)
        self.assertEqual(dict(o.intervals(d)), results)

    def test_all_ties(self):
        d = np.zeros((2, 40), object)
        self.assertEqual(o.measure(d), (((1, 3), 0, None, 0, None, 1), set()))

    def test_large(self):
        d = np.full((2, 40), 2**100, object)
        self.assertEqual(o.measure(d)[0], ((1, 1), 819, 1, 40, 1, 1))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            o.measure(np.zeros((2, 39), object))
        with self.assertRaises(TypeError):
            list(o.intervals(np.zeros((2, 40))))
        with self.assertRaises(ValueError):
            o.compare({})
