# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from flanks604cm import np, signs, components, evaluate, contributions, place, span


class TestContext(unittest.TestCase):
    def test_cartesian(self):
        rng = np.random.default_rng(60435)
        w = rng.integers(0, 1 << 40, 49)
        t = int(w[-1])
        soft = rng.normal(size=(40, 2))
        table = signs()
        for s in (16, 38):
            data = components(w, t, soft, s, table)
            i, inside, l, r, a, b, _, _ = data
            labels = np.unique(span(w, s, 18))
            full = inside+l[a][:, None, :]+r[b][None, :, :]
            for x, y in [(2, 3), (5, 1), (7, 7)]:
                host = place(np.array([b[y]]), (s+18)%40, w[x], 6)[0]
                costs = contributions(place(labels, s, host), soft)
                np.testing.assert_allclose(full[x, y], costs[:, (s+np.arange(24))%40].sum(1),
                                           rtol=0, atol=1e-12)
            q = full.mean((0, 1))
            self.assertEqual(evaluate(data)[0], (q >= q[i]-1e-10).sum())

    def test_unavailable(self):
        self.assertIsNone(components(np.arange(24), 31, np.ones((40, 2)), 0, signs()))

    def test_ties(self):
        v = evaluate(components(np.arange(25), 7, np.zeros((40, 2)), 0, signs()))
        self.assertEqual((v[0], v[6], v[8]), (25, 25, 0))
