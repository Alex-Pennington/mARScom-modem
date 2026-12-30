# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from training604eh import combine, np, scores


class TestTraining(TestCase):
    def test_pool_only(self):
        rng = np.random.default_rng(60408)
        c = rng.normal(size=(40, 2, 4)) + 1j*rng.normal(size=(40, 2, 4))
        u = np.ones((40, 2), bool)
        words, values = combine(c, u, [1, 3], [[5, 3], [3, 1]])
        self.assertEqual(sorted(words.tolist()), [1, 3, 5])
        np.testing.assert_allclose(values, scores(c, u, words))
        self.assertTrue((np.diff(values) <= 0).all())

    def test_tied_leader(self):
        with self.assertRaises(AssertionError):
            combine(np.ones((40, 1, 4), complex), np.ones((40, 1), bool),
                    [1], [[2]])
