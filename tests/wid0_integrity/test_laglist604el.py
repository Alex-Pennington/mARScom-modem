# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from laglist604el import np, train, rank, encoded, WEIGHTS


class TestLagList(TestCase):
    def test_direct_training(self):
        rng = np.random.default_rng(60412)
        c = rng.normal(size=(40, 2, 4)) + 1j*rng.normal(size=(40, 2, 4))
        labels = encoded(75622)
        actual = train(c, labels)
        for i in (0, 9, 21, 39):
            taps = np.zeros(2, complex)
            weight = 0
            for j in range(40):
                k = abs(i-j)
                if 1 <= k <= 8:
                    taps += (9-k)*WEIGHTS[k-1]*c[j, :, labels[j]]
                    weight += 9-k
            np.testing.assert_allclose(actual[i], (taps.conj() @ c[i]).real/weight)

    def test_rank(self):
        rng = np.random.default_rng(60413)
        c = rng.normal(size=(40, 2, 4)) + 1j*rng.normal(size=(40, 2, 4))
        words, scores = rank(c, np.array([23, 5, 337, 0]))
        for w, s in zip(words, scores, strict=True):
            labels = encoded(w)
            self.assertAlmostEqual(s, train(c, labels)[np.arange(40), labels].sum())
        self.assertTrue((np.diff(scores) <= 0).all())
