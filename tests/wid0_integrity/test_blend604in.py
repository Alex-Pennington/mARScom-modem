# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import numpy as np
from blend604in import count_singles, groups, rivals, signs, verify
from local604ih import encode


class Blending(TestCase):
    def test_independent_digit_order(self):
        words = [0, 1, 0x123456789a, 0x5566aacc55] + [1 << i for i in range(40)]
        digits = encode(words)
        wire = np.stack((digits >> 1, digits & 1), axis=-1).reshape(len(words), 80)
        np.testing.assert_array_equal(signs(words), 1-2*wire[:, np.arange(80)*11 % 80])

    def test_disjoint(self):
        delta = np.array([[1, 2], [2, -1], [-1, 3], [0, -2]])
        soft = np.eye(2)
        gap = delta @ soft.T
        singles, pairs = groups(gap)
        self.assertEqual(singles, [0])
        self.assertEqual(verify(delta, soft, singles, pairs), 2)
        count_singles(delta, soft, gap, singles)
        for invalid in ([(1, 2), (2, 3)], [(1, 3)], [(0, 2)], [(1, 1)]):
            with self.assertRaises(ValueError):
                verify(delta, soft, singles, invalid)
        with self.assertRaises(ValueError):
            count_singles(delta, soft, gap, [])

    def test_strict_integer_sign(self):
        d = np.array([[1, 1, -1]])
        x = np.array([[1., 2.0**-90, 1.]])
        self.assertEqual(verify(d, x, [0], []), 1)
        x[0, 1] = 0.
        with self.assertRaises(ValueError):
            verify(d, x, [0], [])

    def test_universe(self):
        pool = rivals(1, [1, 0, 8, 15, 15])
        self.assertEqual(len(pool), 821)
        self.assertNotIn(1, pool)
        self.assertEqual(len(pool), len(set(pool)))
