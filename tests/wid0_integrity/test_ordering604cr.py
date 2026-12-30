# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from ordering604cr import metrics, np


class TestRank(unittest.TestCase):
    def test_dominance_and_ties(self):
        x = np.array([[1., 2., 3.], [1., 2., 3.], [1.1, 2.1, 3.1], [2., 1., 3.]])
        ranks, k = metrics(x, 0)
        self.assertEqual(k, 1)
        self.assertEqual(ranks.tolist(), [4, 3, 4])

    def test_monotone_rescaling(self):
        x = np.arange(28).reshape(4, 7)
        ranks, k = metrics(x*np.arange(1, 8), 1)
        self.assertEqual(k, 2)
        self.assertEqual(ranks.tolist(), [3]*7)
