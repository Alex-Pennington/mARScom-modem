# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import guard604jq as g


class Guard(TestCase):
    def setUp(self):
        self.a = ((0, 1), 10, 4)
        self.b = ((0, 1), 11, 5)
        self.c = ((1, 2), 10, 4)
        self.kept = [self.a, self.b, self.c]
        self.cover = {self.a: 15, self.b: 15, self.c: 20}
        self.rivals = {15: [8], 20: [9, 10]}
        self.targets = (10, 11)

    def test_branches(self):
        keys = list(g.obligations(self.kept, self.cover, self.rivals, self.targets))
        self.assertEqual(len(keys), 5)
        self.assertEqual([k for k in keys if k[3] == 11], [(*self.a, 11, 5)])
        rows = [(key, 'excluded', []) for key in keys]
        g.verify_joint(keys, rows)
        for bad in (rows[:-1], rows[1:]+[rows[1]], [(keys[0], 'witness', [])]+rows[1:]):
            with self.assertRaises(ValueError):
                g.verify_joint(keys, bad)

    def test_malformed(self):
        for table in [{}, {**self.cover, self.a: 10}, {**self.cover, self.a: 1}]:
            with self.assertRaises(ValueError):
                list(g.obligations(self.kept, table, self.rivals, self.targets))
        for group in [[], [9, 9]]:
            with self.assertRaises(ValueError):
                list(g.obligations(self.kept, self.cover, {15: group, 20: [2]}, self.targets))

    def test_missing_or_open(self):
        args = ([(0, 1)], {10: [4], 11: [5]})
        rows = [(self.a, 'reused', []), (self.b, 'witness', [])]
        self.assertEqual(g.survivors(*args, rows, self.targets), [self.b])
        for bad in [rows[1:], rows[:1]*2, [rows[0], (self.b, 'open', [])]]:
            with self.assertRaises(ValueError):
                g.survivors(*args, bad, self.targets)
