# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
from unittest import TestCase
from unittest.mock import patch

import six604kf as s


class Coverage(TestCase):
    def setUp(self):
        self.a, self.b = (1, 2), (2, 3)
        self.groups = [self.a, self.b]
        self.targets = (4, 5)
        self.rivals = {4: [10, 11], 5: [12]}
        self.rows = [((a, i, v), 'unprotected' if a == self.a else 'reused', ())
                     for a in self.groups for i in self.targets for v in self.rivals[i]]

    def test_concurrent(self):
        self.assertEqual(s.losses(self.groups, self.targets, self.rivals, self.rows), {self.a: 2})
        self.rows[2] = ((self.a, 5, 12), 'excluded', ())
        self.assertEqual(s.losses(self.groups, self.targets, self.rivals, self.rows), {self.a: 1})

    def test_no_double_count(self):
        need = Counter({self.a: 2, self.b: 2})
        for path in (4, 5):
            with self.assertRaises(ValueError):
                s.reduce_need(need, {path}, self.targets, self.rivals, self.rows)
        for paths in [(1, 4), (4, 4), (4,)]:
            with self.assertRaises(ValueError):
                s.losses(self.groups, paths, self.rivals, self.rows)

    def test_missing_and_unchecked(self):
        for rows in [self.rows[1:], self.rows[1:]+self.rows[1:2],
                     self.rows[:-1]+[(self.rows[-1][0], 'witness', ())]]:
            with self.assertRaises(ValueError):
                s.losses(self.groups, self.targets, self.rivals, rows)

    def test_incomplete_spares(self):
        def check(groups, paths):
            if paths == self.targets:
                return self.rivals, self.rows
            self.assertEqual(groups, [self.a])
            return {paths[0]: [8]}, [((self.a, paths[0], 8), 'excluded', ())]

        need, _, _ = s.protect(self.groups, self.targets, (6,), check)
        self.assertEqual(need, {self.a: 1})
        self.assertFalse(s.protect(self.groups, self.targets, (6, 7), check)[0])

    def test_last_spare_must_be_fresh(self):
        for name in ('FIRST', 'SPARES'):
            with patch.object(s, name, (748,)), self.assertRaisesRegex(ValueError, 'last spare'):
                s.settle([], None)

    def test_joint_cartesian(self):
        history = self.rows + [((self.a, 6, i), 'unprotected', ()) for i in (12, 13)]
        keys = s.joint_keys({self.a: 1}, history, {self.a: [(4, 6)]})
        self.assertEqual(set(keys), {(self.a, 4, i, 6, j) for i in (10, 11) for j in (12, 13)})
        for plan in [{}, {self.a: [(4, 9)]}, {self.a: [(4, 4)]}]:
            with self.assertRaises(ValueError):
                s.joint_keys({self.a: 1}, history, plan)
        with self.assertRaises(ValueError):
            s.joint_keys({self.a: 2}, history, {self.a: [(4, 6), (5, 6)]})
