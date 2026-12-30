# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from static604bc import np,solve,score,direct


class Balance(TestCase):
    def test_conflicting_pairs(self):
        d = np.array([[3.,-1.],[-1.,3.]])
        for row in d:
            self.assertAlmostEqual(solve(row[None])[3],-1)
        p,w,lo,hi = solve(d)
        np.testing.assert_allclose(p,[.5,.5])
        np.testing.assert_allclose(w,[.5,.5])
        self.assertAlmostEqual(lo,1)
        self.assertAlmostEqual(hi,1)
        self.assertAlmostEqual(solve(d-1)[2],0)

    def test_raw_scores(self):
        rng = np.random.default_rng(60402)
        c = rng.normal(size=(40,15,4))+1j*rng.normal(size=(40,15,4))
        words = rng.integers(0,2,(11,40))
        np.testing.assert_allclose(score(c,words),[direct(c,v) for v in words],rtol=1e-12)
