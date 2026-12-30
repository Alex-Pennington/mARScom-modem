# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from lagbound604ej import np, parts, bound
from fingers604ee import products


class TestLagBound(TestCase):
    def test_reconstruction(self):
        r = np.random.default_rng(60410)
        z = r.normal(size=(4, 40, 2)) + 1j*r.normal(size=(4, 40, 2))
        np.testing.assert_allclose(parts(z).sum(1), products(z).sum(1), atol=1e-11)
        z.fill(0)
        z[:, [0, 8], 0] = 1.
        result = parts(z)
        self.assertAlmostEqual(result[0, 7, 0], 1/36 + 1/72)
        self.assertEqual(np.count_nonzero(result), 4)

    def test_dual_without_single_dominator(self):
        g = np.array([[4., -2.], [-2., 4.]])
        lo, hi, w, p = bound(g)
        np.testing.assert_allclose([lo, hi], [2., 2.])
        np.testing.assert_allclose(w, 1.)
        np.testing.assert_allclose(p, .5)

    def test_feasible(self):
        lo, hi, w, _ = bound(np.array([[-3., 4.], [-1., 1.]]))
        np.testing.assert_allclose([lo, hi], [-2., -2.])
        np.testing.assert_allclose(w, [2., 0.])
