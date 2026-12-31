# SPDX-License-Identifier: GPL-3.0-or-later
from itertools import combinations
from unittest import TestCase

import seven604kt as u


class Projection(TestCase):
    def setUp(self):
        self.eights = [()] * 26
        self.eights[15] = u.PARENT
        self.groups = list(combinations(u.PARENT, 7))
        self.words = {1448: list(range(96))}
        self.rows = [((a, 1448, v), 'excluded', [(1, a[0], 100, 101)])
                     for a in self.groups for v in range(96)]

    def verify(self, rows):
        return u.verify(self.groups, self.words, rows)

    def test_all_parent_deletions(self):
        self.assertEqual(u.projections(self.eights, self.groups), self.groups)
        self.assertEqual({u.omitted(a) for a in self.groups}, set(u.PARENT))
        for wrong in [self.groups[:-1], self.groups + self.groups[:1]]:
            with self.assertRaises(ValueError):
                u.projections(self.eights, wrong)

    def test_wrong_parent_or_foreign_path(self):
        self.eights[15] = tuple(range(8))
        with self.assertRaises(ValueError):
            u.projections(self.eights, self.groups)
        with self.assertRaises(ValueError):
            u.omitted(tuple(range(7)))

    def test_seven_proofs_can_leave_a_six_unchecked(self):
        # Every proof needs at least one of the first two paths.
        gaps = self.verify(self.rows)
        self.assertEqual(gaps, [(u.PARENT[2:], v) for v in range(96)])

    def test_missing_or_duplicate(self):
        for rows in [self.rows[:-1], self.rows[1:] + self.rows[1:2]]:
            with self.assertRaises(ValueError):
                self.verify(rows)

    def test_omitted_path_may_not_be_reused(self):
        a = self.groups[0]
        self.rows[0] = (a, 1448, 0), 'reused', [(1, u.omitted(a), 100, 101)]
        with self.assertRaisesRegex(ValueError, 'support'):
            self.verify(self.rows)

    def test_witness_or_open_cannot_count(self):
        for tag in ('open', 'witness'):
            self.rows[0] = self.rows[0][0], tag, ()
            with self.assertRaises(ValueError):
                self.verify(self.rows)
