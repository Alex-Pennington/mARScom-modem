# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import lower604kg as kg


class Matching(TestCase):
    def setUp(self):
        self.a = (1, 2)
        self.groups = [self.a]
        self.watch = (4, 5)
        self.rivals = {4: [10, 11], 5: [12]}
        self.rows = [((self.a, i, v), 'unprotected', ())
                     for i in self.watch for v in self.rivals[i]]
        self.spares = {6: [13, 14], 7: [15], 8: [16]}

    def keys(self, special):
        need, plan = kg.assign(self.groups, self.watch, self.rivals, self.rows, 6, special)
        self.assertEqual(need, {self.a: 2})
        return kg.small.match(self.watch, [r[0] for r in self.rows], plan, self.spares)

    def test_one_spare_per_lost_vote(self):
        keys = self.keys({7: [(0, 5, 0)]})
        self.assertEqual(len(keys), 5)
        self.assertEqual(len(set(keys)), 5)
        other = self.keys({7: [(0, 5, 0)], 8: [(0, 4, 1)]})
        self.assertEqual({(v, j) for _, _, v, j, _ in other}, {(10, 6), (11, 8), (12, 7)})

    def test_reject_collision_or_already_counted(self):
        for j in [1, 4, 5, 6]:
            with self.assertRaises(ValueError):
                self.keys({j: [(0, 5, 0)]})

    def test_exception_must_be_open_once(self):
        for indexes in [[(1, 4, 0)], [(0, 5, 1)], [(0, 4, 1)]*2]:
            with self.assertRaises(ValueError):
                self.keys({7: indexes})
        self.rows[0] = self.rows[0][0], 'excluded', ()
        with self.assertRaises(ValueError):
            self.keys({7: [(0, 4, 0)]})

    def test_require_each_pair(self):
        keys = self.keys({7: [(0, 5, 0)]})
        rows = [(key, 'excluded', ()) for key in keys]
        for bad in (rows[:-1], rows[:-1]+rows[:1], rows[:-1]+[(keys[-1], 'witness', ())]):
            with self.assertRaises(ValueError):
                kg.g.verify_joint(keys, bad)

    def test_no_duplicate_rivals(self):
        self.spares[7] *= 2
        with self.assertRaises(ValueError):
            self.keys({7: [(0, 5, 0)]})

    def test_watched_word_required(self):
        self.rows.pop()
        with self.assertRaises(ValueError):
            self.keys({})

    def test_reject_partial_census(self):
        with self.assertRaises(ValueError):
            kg.census(kg.k.PATHS[:-1], [])
        with self.assertRaises(ValueError):
            kg.census(kg.k.PATHS, [(87, 87)])
