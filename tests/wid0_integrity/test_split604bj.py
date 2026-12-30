# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from split604bj import np, agreed, select, masked
from parity604bj import leaders, choose


class SplitTest(unittest.TestCase):
    def test_disjoint_scores(self):
        rng = np.random.default_rng(604)
        c = rng.normal(size=(40, 2, 4))+1j*rng.normal(size=(40, 2, 4))
        pool = rng.integers(2, size=(30, 40))
        w = np.array([.2, .3, .4, .1])
        mask = np.arange(40) % 2 == 0
        x, y, z = leaders(c, w, pool, mask)
        other = c.copy()
        other[~mask] *= 4
        p, q, _ = leaders(other, w, pool, mask)
        np.testing.assert_array_equal(p, x)
        np.testing.assert_allclose(q, 16*y)
        np.testing.assert_array_equal(z, x+y)
        self.assertTrue(agreed(select(masked(c, mask), w, pool), choose(pool, x)))

    def test_ties_and_equal_counts(self):
        words = np.eye(2, dtype=int)
        self.assertIsNone(choose(words, np.ones(2)))
        self.assertFalse(agreed(None, None))
        self.assertFalse(agreed(*words))
        self.assertTrue(agreed(words[0], words[0].copy()))
