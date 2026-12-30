# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from itertools import combinations
from bound604bm import np, minimum, effects, value, masked


class BoundTest(unittest.TestCase):
    def test_all_subsets(self):
        rng = np.random.default_rng(604)
        x = rng.normal(size=10)
        for i in range(len(x)):
            for n in range(1, 11):
                m = minimum(x, i, n)
                exact = min(sum(x[j] for j in seq) for seq in combinations(range(10), n) if i in seq)
                self.assertAlmostEqual(x[m].sum(), exact)

    def test_not_only_minimizer(self):
        rng = np.random.default_rng(604)
        c = rng.normal(size=(40,15,4))+1j*rng.normal(size=(40,15,4))
        w, t = rng.random(30), rng.integers(4, size=40)
        for i in (0, 8, 11, 39):
            v = t.copy()
            v[i] ^= 2
            base, parts = effects(c, w, t, i, v[i])
            for _ in range(5):
                m = rng.random(40) < .5
                m[i] = True
                z = masked(c, m)
                self.assertAlmostEqual(value(z,w,v)-value(z,w,t), base+parts[m].sum(), places=9)
