# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import maximum604ju as m


class Residuals(TestCase):
    def setUp(self):
        self.paths = tuple(range(11))
        self.groups = list(m.remaining(self.paths, [], 9))

    def test_order(self):
        self.assertEqual(len(self.groups), 12)
        self.assertEqual(self.groups[0], self.paths)
        kept = list(m.remaining(self.paths, [(0, 1)], 9))
        self.assertEqual(len(kept), 2)
        self.assertTrue(all(len(x) == 10 for x in kept))
        with self.assertRaises(ValueError):
            m.finish(self.groups[::-1], None)

    def test_pruning(self):
        bound, trials, pruned, win = m.finish(self.groups, lambda ids: ([ids[:2]], None))
        self.assertEqual((bound, win), (9, None))
        self.assertEqual(trials+pruned, {11: 1, 10: 11})
        self.assertEqual(pruned[10], 9)

    def test_early_win(self):
        out = m.finish(self.groups, lambda ids: (None, [1]))
        self.assertEqual(out, (11, {11: 1}, {}, (self.paths, [1])))

    def test_missing_or_malformed_proof(self):
        for bad in [[], [()], [(0, 11)], [(1, 1)]]:
            with self.assertRaises(ValueError):
                m.finish(self.groups, lambda ids: (bad, None))
