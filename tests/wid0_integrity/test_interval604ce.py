# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from interval604ce import audit, np
from weights604ce import ceiling, compare


class TestIntervals(unittest.TestCase):
    def test_changed_alignment_denominator(self):
        m = np.array([[[0., 0.], [2., 0.]], [[0., 1.], [0., 1.]]])
        e = np.array([[10., 10.], [10., 2.]])
        a, b = audit([0, 1], m, e, 0, 1)
        self.assertEqual(a[:2], (2, 1))
        self.assertAlmostEqual(a[2], .3)
        self.assertAlmostEqual(b[3], .1)

    def test_new_winner(self):
        m = np.array([[[1], [2]], [[6], [1]], [[2], [3]]])
        a, _ = audit([0, 1, 3], m, np.full((2, 1), 10.), 0, 1)
        self.assertLess(a[2], 0)
        self.assertGreater(a[3], 0)
        self.assertEqual(a[:2], (2, 2))

    def test_joint_bound(self):
        # Both rivals constrain w0/w2, even though no one row involves both.
        d = np.array([[2., -1., 0.], [0., 2., -1.]])
        cap, w = ceiling(d)
        self.assertAlmostEqual(cap, .25)
        self.assertTrue((d @ w <= 1e-9).all())

    def test_timing_competitor(self):
        m = np.array([[[5., 1.]], [[4., 6.]]])
        rank, margin = compare(m, np.ones((1, 2)), 0, np.ones(1))
        self.assertEqual((rank, margin), (2, -1.))

    def test_equal_possible(self):
        cap, _ = ceiling(np.array([[-1., 0.], [0., -2.]]))
        self.assertAlmostEqual(cap, 1.)
