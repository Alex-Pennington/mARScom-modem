# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import rival604jw as w


class ScalarCoverage(TestCase):
    def test_difference(self):
        paths = (1, 2, 3, 4)
        self.assertEqual(w.difference(paths, [(1, 2)], [(2, 3)], 1),
                         [(2, 3), (2, 3, 4)])

    def test_subset_reuse(self):
        groups = [(1, 2, 3), (1, 2, 4), (2, 3, 4)]
        calls = []

        def solve(ids):
            calls.append(ids)
            return [ids[:2]]

        self.assertEqual(w.replace(groups, solve), ([(1, 2), (2, 3)], 2))
        self.assertEqual(calls, [groups[0], groups[2]])

    def test_reject_empty_invalid(self):
        for bad in [[], [()], [(8, 9)], [(1, 1)]]:
            with self.assertRaises(ValueError):
                w.replace([(1, 2)], lambda _: bad)

    def test_disjoint_votes(self):
        self.assertEqual(len(w.WATCH), len(set(w.WATCH)))
        self.assertNotIn(904, w.WATCH)
        for ids in w.SETS:
            self.assertEqual(len(ids), len(w.WATCH))
            self.assertFalse(set(ids) & {*w.WATCH, 904})
