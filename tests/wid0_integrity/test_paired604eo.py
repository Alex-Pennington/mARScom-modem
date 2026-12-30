# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from paired604eo import EPS, np, interval, witness


class TestPaired(TestCase):
    def test_switching_rivals(self):
        g = np.array([[3., -1.], [-1., 3.]])
        lo, hi = interval(g)
        self.assertAlmostEqual(lo, .25)
        self.assertAlmostEqual(hi, .75)
        self.assertLess(g.min(0).sum(), 0.)
        self.assertGreater(g.sum(1).min(), 0.)

    def test_constant_and_endpoints(self):
        self.assertIsNone(witness([(True, interval(np.array([[EPS, EPS]])))]))
        self.assertEqual(witness([(True, interval(np.array([[1., 1.]])))]), 0.)
        self.assertEqual(witness([(False, (-1., .5)), (False, (.5, 2.))]), .5)
        self.assertIsNone(witness([(True, (0., 1.)), (False, (-1., 2.))]))

    def test_direct(self):
        rng = np.random.default_rng(60415)
        for _ in range(15):
            g = rng.normal(size=(4, 2))
            lo, hi = interval(g)
            for a in np.linspace(0, 1, 101):
                self.assertEqual(lo < a < hi, (g @ [a, 1-a]).min() > EPS)
