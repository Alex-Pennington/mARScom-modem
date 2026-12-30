# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from agree604ei import np, train


class TestAgreement(TestCase):
    def test_no_self_or_disagreement(self):
        c = np.ones((40, 1, 4), complex)
        u = np.ones((40, 1), bool)
        keep = np.arange(40) % 2 == 0
        a = np.zeros(40, int)
        c[~keep, 0, 0] = 200
        c[12, 0, 0] = 10
        q = train(c, u, a, keep)
        self.assertAlmostEqual(q[12, 1], 1.)
        self.assertAlmostEqual(q[13, 1], 1 + 9*8/40)
        self.assertAlmostEqual(q[0, 1], 1.)

    def test_empty_edge(self):
        c = np.ones((40, 1, 4), complex)
        u = np.ones((40, 1), bool)
        keep = np.arange(40) > 8
        keep[0] = True
        with self.assertRaisesRegex(ValueError, 'empty training'):
            train(c, u, np.zeros(40, int), keep)
