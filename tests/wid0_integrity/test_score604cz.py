# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from score604cz import query, select, reachable


class TestScore(unittest.TestCase):
    def test_diagnostic_cannot_win(self):
        self.assertEqual(select({8, 7}, [9], {8: 1, 7: 1, 9: 1, 0: 10}), (8, 9))

    def test_start_and_cap(self):
        self.assertTrue(reachable(0, 0, {}))
        self.assertFalse(reachable(2047, 0, {}))
        self.assertEqual(query([2047, 3, 0], 0), {2047, 3, 0})

    def test_shortest_path(self):
        q = dict.fromkeys(query([15], 0), 1.)
        q[0] = 3.
        self.assertFalse(reachable(15, 0, q))
        q[3] = 2.
        self.assertTrue(reachable(15, 0, q))

    def test_direct(self):
        self.assertFalse(reachable(2, 0, {2: 1, 0: 1}))
        self.assertTrue(reachable(3, 0, {3: 1, 0: 2}))
