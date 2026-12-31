# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import retain604jp as j


class ReplaceVote(TestCase):
    def setUp(self):
        self.sets = [tuple(range(a, a+6)) for a in range(7)]
        self.found = {i: list(range(n)) for i, n in zip(j.TARGETS, (4, 5, 5, 1, 3, 4))}
        self.kept = [(ids, 280, 0) for ids in self.sets[1:]]+[(self.sets[-1], 1500, 4)]
        self.rows = [(k, 'witness' if k in self.kept else 'excluded', None)
                     for ids in self.sets for i, group in self.found.items()
                     for v in group for k in [(ids, i, v)]]

    def test_coverage(self):
        self.assertEqual(set(j.survivors(self.sets, self.found, self.rows)), set(self.kept))
        for rows in [self.rows[:-1], self.rows[1:]+[self.rows[1]],
                     [(self.rows[0][0], 'open', None)]+self.rows[1:]]:
            with self.assertRaises(ValueError):
                j.survivors(self.sets, self.found, rows)

    def test_two_challenges(self):
        keys = list(j.intersections(self.kept, range(4)))
        self.assertEqual(j.verify(self.kept, range(4), keys), {845: 28, 1500: 1})
        single = [k for k in keys if k[3] == 845]
        for bad in [single, single+[single[0]], keys[:-1]]:
            with self.assertRaises(ValueError):
                j.verify(self.kept, range(4), bad)
        with self.assertRaises(ValueError):
            j.verify(self.kept, [1, 2, 3, 3], keys)

    def test_no_cross_subset(self):
        keys = list(j.intersections(self.kept, range(4)))
        for ids, i, v, k, w in keys:
            if k != 845:
                self.assertEqual(ids, self.sets[-1])
                self.assertEqual((i, k), (280, 1500))
