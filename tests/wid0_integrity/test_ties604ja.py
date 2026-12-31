# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import numpy as np

import ties604ja as t


class Exposure(TestCase):
    def test_strict_and_tied(self):
        a = np.ones((3, 80))
        b = a*2
        a[1, 0] = -1
        b[1, 1] = -1
        x, y, ties = t.endpoints(a, b)
        self.assertEqual(ties, 38)
        for j in range(80):
            k = (11*j % 80)//2
            np.testing.assert_array_equal(x[:, j], (b if k == 0 else a)[:, j])
            np.testing.assert_array_equal(y[:, j], (a if k == 5 else b)[:, j])

    def test_empty_and_invalid(self):
        a = np.zeros((2, 80))
        self.assertEqual(t.endpoints(a, a)[2], 40)
        with self.assertRaises(ValueError):
            t.endpoints(a, a[:1])

    def test_no_tie(self):
        a = np.ones((2, 80))
        b = a.copy()
        b[0] = -1
        x, y, ties = t.endpoints(a, b)
        self.assertEqual(ties, 0)
        np.testing.assert_array_equal(x, y)
        np.testing.assert_array_equal(x, a)
