# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from phase604bf import np, direct, features


class TestPhase(unittest.TestCase):
    def test_rotation_and_sums(self):
        rng = np.random.default_rng(604)
        a, b = rng.normal(size=(2, 40, 15, 4))
        c = a+1j*b
        words = rng.integers(2, size=(8, 40))
        q = features(c, words)
        np.testing.assert_allclose(q, [direct(c, row) for row in words], atol=1e-12)
        rotated = c*np.exp(1j*rng.normal(size=(1, 15, 1)))
        np.testing.assert_allclose(features(rotated, words), q, atol=1e-12)

    def test_lag_endpoints(self):
        c = np.zeros((40, 1, 4), dtype=complex)
        c[[0, 8, 17, 39]] = 1
        q, = features(c, np.zeros((1, 40), int))
        np.testing.assert_allclose(q, [4, 1/36])
