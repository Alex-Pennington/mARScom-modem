# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from grid604dr import np, order_words


class TestGrid(unittest.TestCase):
    def test_signs_and_ties(self):
        ids = [7, 1, 1, 2]
        q = np.array([[.5, .3], [.4, .7], [.4, .7], [.3, .5]])
        ordered, values = order_words(ids, q)
        self.assertEqual(ordered, [1, 7, 2])
        self.assertEqual(len(values), 3)

    def test_disagreement(self):
        with self.assertRaises(AssertionError):
            order_words([2, 2], np.eye(2))
        with self.assertRaises(AssertionError):
            order_words([2], np.array([[np.nan, 0.]]))
