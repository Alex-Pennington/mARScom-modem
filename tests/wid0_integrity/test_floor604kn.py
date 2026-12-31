# SPDX-License-Identifier: GPL-3.0-or-later
from itertools import combinations
from unittest import TestCase

import floor604kn as s


class Control(TestCase):
    def setUp(self):
        self.sets = list(combinations(range(11), 6))
        self.plan = s.pairs(self.sets)
        self.history = [((self.sets[g], i, i+1), 'unprotected', None)
                        for g, p, q in s.CONTROLS for i in (p, q)]
        self.keys = s.control_keys(self.sets, self.history, self.plan)
        self.rows = [(k, 'witness', None) for k in self.keys]

    def test_plan_is_disjoint(self):
        self.assertEqual(len(self.plan), 10)
        self.assertEqual(sum(map(len, self.plan.values())), 11)
        for pairs in self.plan.values():
            self.assertEqual(len(set().union(*pairs)), 2*len(pairs))

    def test_reversed_control_pair(self):
        self.plan[self.sets[318]] = [(819, 1448)]
        with self.assertRaisesRegex(ValueError, 'credited'):
            s.control_keys(self.sets, self.history, self.plan)

    def test_control_must_be_open(self):
        key, _, _ = self.history[-2]
        self.history[-2] = key, 'excluded', None
        with self.assertRaisesRegex(ValueError, 'missing'):
            s.control_keys(self.sets, self.history, self.plan)

    def test_unresolved_joint(self):
        key, _, _ = self.rows[0]
        self.rows[0] = key, 'open', None
        with self.assertRaisesRegex(ValueError, 'witness'):
            s.controls(self.sets, self.keys, self.rows, None)

    def test_only_one_path_lost(self):
        with self.assertRaisesRegex(ValueError, 'contradictory'):
            s.controls(self.sets, self.keys, self.rows, lambda *_: (6, 7, 12, (1448,)))

    def test_missing_rows(self):
        with self.assertRaisesRegex(ValueError, 'incomplete'):
            s.controls(self.sets, self.keys, self.rows[:-1], None)

    def test_projection_to_six(self):
        parent = tuple(range(8))
        previous = [((parent, i, 7), 'unprotected', None) for i in (748, 1448)]
        history = [((a, i, 7), 'unprotected', None)
                   for a in combinations(parent, 6) for i in (748, 1448)]
        projected = s.seven.check_double_loss(parent, self.sets, previous, history, {}, size=6)
        self.assertEqual(len(projected), 28)
        with self.assertRaisesRegex(ValueError, 'observed'):
            s.seven.check_double_loss(parent, self.sets, previous, history[1:], {}, size=6)
