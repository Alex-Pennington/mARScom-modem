# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from windows604bk import np, windows, scores, masked, features


class WindowTest(unittest.TestCase):
    def test_balanced_windows(self):
        m = windows()
        self.assertEqual(len(np.unique(m, axis=0)), 40)
        self.assertTrue((m.sum(1) == 20).all())
        np.testing.assert_array_equal(m[:20], ~m[20:])

    def test_nonwrapping(self):
        rng = np.random.default_rng(604)
        z = rng.normal(size=(40, 15, 4))+1j*rng.normal(size=(40, 15, 4))
        pool = rng.integers(2, size=(12, 40))
        w = np.zeros(30)
        w[[0, 17, 29]] = [.2, .5, .3]
        q = scores(z, w, pool, windows())
        for row, m in zip(q, windows()):
            np.testing.assert_allclose(row, features(masked(z, m), pool)@w, atol=1e-12)
