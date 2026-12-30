# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from exact604be import np, encode, digits, powers, lower, Fraction


class TestExact(unittest.TestCase):
    def test_wrap_and_interleave(self):
        rows = np.vstack((np.eye(40, dtype=int), np.ones((1, 40), int),
                          np.random.default_rng(604).integers(2, size=(15, 40))))
        np.testing.assert_array_equal([encode(r) for r in rows], digits(rows))

    def test_exact_power(self):
        c = np.array([complex(-0.5, 0.125), complex(2**-65, 1)])
        p, s = powers(c)
        self.assertEqual(Fraction(p[0], s*s), Fraction(17, 64))
        self.assertEqual(Fraction(p[1], s*s), 1+Fraction(1, 2**130))

    def test_mixture_and_tie(self):
        rivals = [[5, 0], [0, 5]]
        self.assertEqual(lower([2, 2], rivals, [1, 1]), Fraction(1, 4))
        self.assertEqual(lower([2, 2], rivals, [2, 3]), 0)
        self.assertLess(lower([2, 2], rivals, [1, 3]), 0)
