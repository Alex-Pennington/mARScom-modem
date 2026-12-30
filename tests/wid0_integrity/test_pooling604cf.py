# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from pooling604cf import np, explained, pairings


def moments(x, y):
    gram = x.conj().T @ x
    rhs = x.conj().T @ y
    return np.r_[gram.diagonal().real, gram[0, 1].real, gram[0, 1].imag,
                 np.stack([rhs[0].real, rhs[0].imag, rhs[1].real, rhs[1].imag], axis=1).ravel()]


class TestPairing(unittest.TestCase):
    def test_complex_fit(self):
        rng = np.random.default_rng(604)
        a = rng.normal(size=(16, 5)) + 1j*rng.normal(size=(16, 5))
        x, y = a[:, :2], a[:, 2:]
        ref = x @ np.linalg.lstsq(x, y, rcond=None)[0]
        pooled = moments(x[:8], y[:8])+moments(x[8:], y[8:])
        np.testing.assert_allclose(explained(pooled), (abs(ref)**2).sum(0), atol=1e-12, rtol=0)

    def test_reversal(self):
        x = np.eye(2)
        y = np.ones((2, 3))
        pos, neg = moments(x, y), moments(x, -y)
        np.testing.assert_allclose(explained(pos+neg), 0.)
        np.testing.assert_allclose(explained(pos+pos), 2*explained(pos))

    def test_disjoint(self):
        for name, p in pairings(26).items():
            np.testing.assert_array_equal(np.sort(p.ravel()), np.arange(26))
            self.assertTrue(np.all(p[:, 1]-p[:, 0] == (1 if name == 'adjacent' else 13)))
        with self.assertRaises(AssertionError):
            pairings(25)
