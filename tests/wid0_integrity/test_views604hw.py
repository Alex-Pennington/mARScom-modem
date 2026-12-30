# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from views604hw import stats


class Views(unittest.TestCase):
    def test_disjoint_occurrences_are_not_paired(self):
        rows = [(i, 3, i % 2, (i+1) % 2) for i in range(1, 1537)]
        train, native, raw, common, joint = stats(rows, 0)
        self.assertEqual(train, (1, 0, 2))
        self.assertEqual(native, (2, 768, 0))
        self.assertEqual(raw, native)
        self.assertEqual(common, (2, 1, 0))
        self.assertEqual(joint, (0, 0, None))

    def test_duplicates_and_missing_paths(self):
        rows = [(i, 2, 1, 1) for i in range(1, 1537)]
        self.assertEqual(stats(rows, 1)[-1], (1, 1536, 0))
        self.assertRaises(ValueError, stats, rows[:-1], 1)
        self.assertRaises(ValueError, stats, rows[:-1]+[rows[0]], 1)

    def test_shortlist_includes_boundary_ties(self):
        from views604hw import shortlist
        rows = [(i, 0, i, i) for i in range(10)]
        rows.append((10, 0, 7, 7))
        self.assertEqual(shortlist(rows, 0)[:2], [(1, 3), (10, 0)])
        self.assertEqual(shortlist([(1, 0, 1, 2)], 0)[0], (0, None))
