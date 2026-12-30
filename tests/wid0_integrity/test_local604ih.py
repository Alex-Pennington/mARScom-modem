# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
import numpy as np
from local604ih import encode, proximity


class Local(unittest.TestCase):
    def test_transmitted_order(self):
        # Compare each one-bit basis with the Short transmitter's cyclic indexing.
        words = [1 << k for k in range(40)]
        for w, row in zip(words, encode(words)):
            def bit(j):
                return (w >> (39 - j%40)) & 1
            symbols = [0]*80
            for j in range(40):
                reg = sum(bit(j+6-k) << k for k in range(7))
                symbols[(2*j)*11 % 80] = (reg & 0o155).bit_count() % 2
                symbols[(2*j+1)*11 % 80] = (reg & 0o117).bit_count() % 2
            np.testing.assert_array_equal(row, [2*x+y for x, y in zip(symbols[::2], symbols[1::2])])

    def test_all_ties(self):
        result = proximity([(0, 0)]+[(1 << k, k%2) for k in range(40)], 0)
        self.assertGreater(result[7], 1)
        self.assertEqual(result[-2:], (0, 1))
        with self.assertRaises(ValueError):
            proximity([(0, 0), (0, 1)], 0)
