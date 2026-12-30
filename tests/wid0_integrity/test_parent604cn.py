# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from parent604cn import search, expand


class TestParent(unittest.TestCase):
    def test_displaced_parent_not_in_union(self):
        pool = [31 << (i*5) for i in range(8)]
        t, retired = 0, pool[-1]^1
        q = dict.fromkeys([*pool, t, *expand(pool+[t])], 0.)
        q.update({w: 10-i for i, w in enumerate(pool)})
        q.update({t: 11, retired: 12})
        self.assertEqual(search(pool, q)[2], retired)
        _, active, winner = search(pool+[t], q)
        self.assertNotIn(retired, active)
        self.assertEqual(winner, t)

    def test_new_rival(self):
        pool = [31 << (i*5) for i in range(8)]
        q = dict.fromkeys([*pool, 0, *expand(pool+[0])], 0.)
        q.update({0: 10, 3: 11})
        self.assertNotIn(3, search(pool, q)[1])
        self.assertEqual(search(pool+[0], q)[2], 3)

    def test_order_and_duplicate(self):
        pool = [0, 0, 1]
        q = dict.fromkeys([*pool, *expand(pool)], 0.)
        p, _, winner = search(pool, q)
        self.assertEqual(p, [1, 0, 0])
        self.assertEqual(winner, (1 << 39)+(1 << 38)+1)
