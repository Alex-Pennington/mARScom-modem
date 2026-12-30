# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from blend604ch import np, feasible, overlap, leaders


class TestBlend(unittest.TestCase):
    def test_choice_of_alignment(self):
        old = np.array([[1., 0.], [.75, 0.]])
        new = np.array([[0., 1.], [.75, 0.]])
        self.assertEqual(list(feasible(old, new, 0)), [(0, 0., .25), (1, .75, 1.)])

    def test_tie_only(self):
        x = np.array([[1.], [2.], [0.]])
        y = np.array([[1.], [0.], [2.]])
        self.assertEqual(list(feasible(x, y, 0)), [(0, .5, .5)])
        self.assertEqual(overlap([(0, 0., .5)], [(2, .5, 1.)]), [(.5, .5)])

    def test_incompatible_rivals(self):
        x = np.array([[1.], [3.], [0.]])
        y = np.array([[1.], [0.], [3.]])
        self.assertEqual(list(feasible(x, y, 0)), [])
        self.assertEqual(overlap([(0, 0., .25)], [(1, .5, 1.)]), [])

    def test_all_offsets(self):
        x = np.array([[.25, .4], [.3, .5]])
        self.assertEqual(list(feasible(x, x, 0)), [])
        self.assertEqual(list(feasible(x, x, 1)), [(1, 0., 1.)])

    def test_envelope(self):
        x = np.array([[2., 0.], [0., 0.], [0., 1.25]])
        y = np.array([[0., 0.], [0., 2.], [0., 1.25]])
        ids = [0, 1, 3]
        self.assertEqual(list(leaders(x, y, ids, 0, 0., 1.)),
                         [(0., .375, 0), (.375, .625, 2), (.625, 1., 1)])
        self.assertEqual(list(leaders(x, y, ids, 0, .75, 1.)), [(.75, 1., 1)])

    def test_parent_interval_bound(self):
        from parents604ch import certify
        # An excluded line can be ahead in the middle when the maximum
        # of two included timing lines has a valley.
        old = np.array([[1., 0.], [.6, .6]])
        new = np.array([[0., 1.], [.6, .6]])
        self.assertLess(certify(old, new, 0., 1, 1), 0)
        self.assertGreater(certify(old, new, .8, 1, 1), 0)
