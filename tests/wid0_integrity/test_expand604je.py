# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from unittest.mock import patch

import numpy as np

import expand604je as e


class Expansion(TestCase):
    def test_replay(self):
        a = np.zeros((6, 80))
        b = np.ones_like(a)
        exposed = np.arange(80) < 58
        views = (a, None, a, b, exposed)
        row = e.proposal(views, 1, 3)
        self.assertTrue(np.array_equal(row, e.proposal(views, 1, 3)))
        self.assertFalse(row[58:].any())
        self.assertFalse(np.array_equal(row, e.proposal(views, 2, 3)))
        self.assertFalse(np.array_equal(row, e.proposal(views, 1, 4)))

    def test_reject_extra_truth_or_tie(self):
        for bad in [(9, 1), (4, 2)]:
            with patch.object(e.d, 'split', return_value=({7}, {0: {1}})), \
                 patch.object(e.d, 'stats', return_value=e.d.EXPECTED), \
                 patch.object(e.d, 'match', return_value=({}, {0}, set())), \
                 patch.object(e, 'proposal', return_value=[1]):
                with self.assertRaises(ValueError):
                    e.expand(9, {0: {}}, None, lambda k, v: [bad])

    def test_mask_audit(self):
        base = np.zeros((1536, 80))
        views = (base, None, base, np.ones_like(base), np.zeros(80, bool))
        groups = {i: {0 if i < 7 else i: base[i]} for i in range(1536)}
        groups[0] = {0: np.ones(80)}
        with self.assertRaises(ValueError):
            e.verify(groups, 0, views, None)

    def test_deficit_and_budget(self):
        self.assertEqual(sum(r[0] for r in e.EXPECTED), 3042)
        for _, _, _, paired, paths, words, deficit in e.EXPECTED:
            self.assertEqual(1529-paired, deficit)
            self.assertEqual(paths-6*words, deficit)
