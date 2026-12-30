# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from visible604bl import generator, rank, np, digits
from neighbors604bl import gains, value, masked


class CodeTest(unittest.TestCase):
    def test_projection(self):
        g = generator()
        self.assertEqual(rank(g, np.arange(40) < 20), 40)
        self.assertEqual(rank(g, np.arange(40) < 19), 38)
        self.assertEqual(rank(g, np.arange(40) < 21), 40)
        self.assertEqual(rank(np.zeros_like(g), np.ones(40, bool)), 0)

    def test_substitution(self):
        rng = np.random.default_rng(604)
        z = rng.normal(size=(40,15,4))+1j*rng.normal(size=(40,15,4))
        w = rng.random(30)
        m = np.arange(40) % 2 == 1
        t = digits(rng.integers(2, size=(1,40)))[0]
        q = gains(z, w, t, m)
        c = masked(z, m)
        ref = value(c, w, t)
        for i in range(40):
            for j in range(4):
                x = t.copy()
                x[i] = j
                self.assertAlmostEqual(q[i,j], value(c, w, x)-ref, places=9)
