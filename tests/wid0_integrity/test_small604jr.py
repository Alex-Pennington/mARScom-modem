# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import small604jr as m


class Match(TestCase):
    def setUp(self):
        self.a = ((1, 2), 4, 10)
        self.b = ((1, 2), 5, 11)
        self.c = ((1, 3), 5, 12)
        self.p = {self.a: 6, self.b: 7, self.c: 6}
        self.r = {6: [15], 7: [20, 30]}

    def test_concurrent(self):
        keys = m.match((4, 5), list(self.p), self.p, self.r)
        self.assertEqual(keys, [(*self.a, 6, 15), (*self.b, 7, 20),
                                (*self.b, 7, 30), (*self.c, 6, 15)])
        same = ((1, 2), 4, 13)
        plan = {**self.p, same: 6}
        self.assertEqual(len(m.match((4, 5), list(plan), plan, self.r)), 5)

    def test_collision_or_missing_event(self):
        for p in [{}, *({**self.p, self.b: i} for i in (1, 4, 5, 6, 8))]:
            with self.assertRaises(ValueError):
                m.match((4, 5), list(self.p), p, self.r)

    def test_bad_lists(self):
        for r in [{6: [], 7: [2]}, {6: [1], 7: [2, 2]}]:
            with self.assertRaises(ValueError):
                m.match((4, 5), list(self.p), self.p, r)
        with self.assertRaises(ValueError):
            m.match((4, 5), list(self.p)+[self.c], self.p, self.r)
