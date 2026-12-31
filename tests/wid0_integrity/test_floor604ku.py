# SPDX-License-Identifier: GPL-3.0-or-later
from itertools import combinations
from unittest import TestCase
from unittest.mock import patch

import floor604ku as f


class Conservative(TestCase):
    def test_no_relaxed_positive_used_as_witness(self):
        choices = {10: {11: [], 12: []}, 20: {11: []}, 30: {9: []}}
        for tag in ('open', 'witness'):
            with patch.object(f.p.s.n.m, 'challengers', return_value=(9, {30: [41]})), \
                 patch.object(f.p.q, 'build', return_value=()), \
                 patch.object(f.p.q, 'strict', return_value=(tag, [5])) as decide:
                rows = list(f.e.screen(None, 12, choices, 9, [(10, 20)], (30,), [],
                                       conservative=True))
                self.assertEqual(rows[1], (((10, 20), 30, 41), 'unprotected', None))
                self.assertEqual(decide.call_count, 2)
                for call in decide.call_args_list:
                    self.assertEqual(call.args[3], ())
                    self.assertEqual(call.kwargs['limit'], 1)
                    self.assertIs(call.kwargs['endpoints'], f.p.ends)

    def test_independent_losses(self):
        a = (1, 2, 3)
        history = [((a, i, v), 'unprotected', None)
                   for i in (4, 5, 6, 7) for v in (10, 11)]
        need = {a: 2}
        with self.assertRaisesRegex(ValueError, 'overlapping'):
            f.six.joint_keys(need, history, {a: [(4, 5), (5, 7)]})
        keys = f.six.joint_keys(need, history, {a: [(4, 5), (6, 7)]})
        self.assertEqual(len(keys), 8)
        with self.assertRaisesRegex(ValueError, 'incomplete'):
            f.g.verify_joint(keys, [(key, 'excluded', ()) for key in keys[1:]])

    def test_preserve_both_observed_losses(self):
        parent = f.k.PARENT
        children = f.k.projections([()] * 15 + [parent] + [()] * 10,
                                   list(combinations(parent, 7)))
        groups = [(i,) for i in range(130)]
        for n, child in zip((57, 59, 61, 65, 74, 83, 93, 107), children, strict=True):
            groups[n] = child

        def risks(a, pair):
            return [((a, i, 1), 'unprotected', None) for i in pair]

        earlier = risks(parent, (748, 1448))
        rows = [r for a in children for r in risks(a, (748, 1448))]
        rows.extend(((groups[101], i, 1), 'excluded', ()) for i in f.FIRST)
        f.check_controls(groups, earlier, rows, {})
        for a, pair in [(children[0], (748, 1448)), (groups[101], (1052, 819))]:
            with self.assertRaises(ValueError):
                f.check_controls(groups, earlier, rows, {a: [pair]})
        for damaged in (rows[:-1], rows[1:], rows + risks(groups[101], (819, 1052))):
            with self.assertRaises(ValueError):
                f.check_controls(groups, earlier, damaged, {})

    def test_transfer_uses_prior_word_not_new_position(self):
        groups = [(i,) for i in range(130)]
        words = {748: list(range(9)), 1448: list(range(64))}
        records = [(((n,), i, ix), 'excluded', [(1, n, 71, 99)])
                   for n, i, ix in f.PRIOR]
        with patch.object(f.p.s.n.m, 'challengers', return_value=(88, words)), \
             patch.object(f.p.q, 'confirm') as confirm:
            self.assertEqual(f.transfer(None, 71, {1: {33: []}}, 88, groups, records), 13)
            self.assertEqual(confirm.call_count, 13)
            for call, (n, i, ix) in zip(confirm.call_args_list, f.PRIOR, strict=True):
                self.assertEqual(call.args, (None, 71, (n,), ix, 88, [(1, n, 71, 99)], f.p.h.ends, i))
            with self.assertRaisesRegex(ValueError, 'missing'):
                f.transfer(None, 71, {1: {33: []}}, 88, groups, records[:-1])

    def test_triples_are_cartesian(self):
        groups = [(i,) for i in range(130)]
        history = [((groups[n], i, v), 'unprotected', None)
                   for n in (28, 57, 83, 125)
                   for i in (748, 1448, 819 if n == 28 else 280)
                   for v in range(2 if i == 748 and n in (28, 125) else 1)]
        keys = list(f.triples(groups, history))
        self.assertEqual([n for n, _ in keys], [28, 28, 57, 83, 125, 125])
        self.assertEqual(len(set(keys)), 6)
        with self.assertRaisesRegex(ValueError, 'triple risks'):
            list(f.triples(groups, history[:-1]))

        def replay(n, conditions):
            return ('witness', []) if (n, conditions) == keys[-1] else ('excluded', [])

        with patch.object(f.p.q, 'confirm_many') as verify:
            f.simultaneous(None, 2, {0: {1: []}}, 3, groups, history,
                           lambda z: (groups[125], 7, 9, (748, 1448, 280)), replay)
            self.assertEqual(verify.call_count, 5)
            with self.assertRaisesRegex(ValueError, 'triple control'):
                f.simultaneous(None, 2, {0: {1: []}}, 3, groups, history,
                               lambda z: (groups[125], 7, 9, (748, 1448)), replay)
