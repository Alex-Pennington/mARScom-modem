# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from predict604ci import np, prediction, scores
from test_pooling604cf import moments


class TestPrediction(unittest.TestCase):
    def test_disjoint(self):
        rng = np.random.default_rng(60431)
        z = rng.normal(size=(192, 5))+1j*rng.normal(size=(192, 5))
        x, y = z[:96, :2], z[:96, 2:]
        a, b = z[96:, :2], z[96:, 2:]
        h = np.linalg.lstsq(x, y, rcond=None)[0]
        predicted = (abs(b)**2-abs(b-a@h)**2).sum(0)
        np.testing.assert_allclose(prediction(moments(x, y), moments(a, b)), predicted,
                                   rtol=0, atol=1e-12)

    def test_negative_is_retained(self):
        x, y = np.eye(2), np.ones((2, 3))
        np.testing.assert_allclose(prediction(moments(x, y), moments(x, -y)), -6.)

    def test_endpoints(self):
        x, y = np.eye(2), np.ones((2, 3))
        m = np.array([[moments(x, y), moments(x, 2*y)]])
        e = np.array([[2.]*3, [8.]*3])
        out = scores(m, e)
        np.testing.assert_allclose(out['forward'], .75)
        np.testing.assert_allclose(out['reverse'], 0.)
        np.testing.assert_allclose(out['mean'], .375)

    def test_circular_splice(self):
        from reach604ci import splice
        rng = np.random.default_rng(60432)
        for n in range(3, 10):
            t, *ids = rng.choice(1 << n, size=6, replace=False).tolist()
            counts = []
            for a in range(n):
                for b in range(a+1, n):
                    mask = (1 << b)-(1 << a)
                    counts.append(min((t ^ ((x & mask) | (y & ~mask))).bit_count()
                                      for x in ids for y in ids))
            self.assertEqual(splice(ids, t, n), (min(counts), counts.count(min(counts))))

    def test_minimum_prefix(self):
        from reach604ci import prefix
        ids = np.array([15, 12, 3, 7])
        q = np.array([4., 3., 2., 1.])
        self.assertEqual(prefix(ids, 0, q, 0), 3)
        self.assertIsNone(prefix(ids[:2], 0, q[:2], 0))
