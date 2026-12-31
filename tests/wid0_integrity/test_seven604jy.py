# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import seven604jy as y


class Sevens(TestCase):
    def setUp(self):
        self.sets = [tuple(range(i, i+7)) for i in range(113)]
        self.found = {k: list(range(n)) for k, n in zip(y.WATCH, (1, 3, 4, 4, 4, 5, 5))}
        self.rows = [((a, i, v), 'witness' if j in (49, 71, 108) and i == 280 and v == 0
                      else 'excluded', []) for j, a in enumerate(self.sets)
                     for i, vs in self.found.items() for v in vs]

    def test_dimension(self):
        with self.assertRaises(ValueError):
            y.h.classify(self.sets, set(), lambda _: None)
        self.assertEqual(y.h.classify(self.sets, set(), lambda _: None, size=7), (self.sets, []))

    def test_distinct_regions(self):
        events = y.residual(self.sets, self.found, self.rows)
        keys = list(y.g.obligations(events, dict.fromkeys(events, 1052), {1052: range(7)}, y.WATCH))
        self.assertEqual(len(set(keys)), 21)
        with self.assertRaises(ValueError):
            y.g.verify_joint(keys, [(k, 'excluded', []) for k in keys[:-1]])

    def test_coverage(self):
        for rows in [self.rows[1:], self.rows + self.rows[:1],
                     [(self.rows[0][0], 'witness', [])] + self.rows[1:]]:
            with self.assertRaises(ValueError):
                y.residual(self.sets, self.found, rows)
