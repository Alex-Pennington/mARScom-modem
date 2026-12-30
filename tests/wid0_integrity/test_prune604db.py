# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from prune604db import rank, improve, expand


class TestPrune(unittest.TestCase):
    def test_rank(self):
        self.assertEqual(rank([7, 7, 8, 2], {7: 3, 8: 3, 2: 4}), [2, 8, 7])

    def test_converging_parents(self):
        q = dict.fromkeys(expand([0, 3]), 0)
        q.update({0: 2, 3: 2, 1: 3, 2: 2})
        flat, groups = improve([0, 3], q)
        self.assertEqual(flat, [1])
        self.assertEqual(groups, {0: [1], 3: [1]})

    def test_empty(self):
        self.assertEqual(improve([], {}), ([], {}))
