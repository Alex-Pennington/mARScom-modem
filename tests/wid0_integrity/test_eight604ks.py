# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from unittest.mock import patch

import eight604ks as s


class Screening(TestCase):
    def setUp(self):
        self.ids = (10, 20)
        self.choices = {10: {71: [], 99: []}, 20: {72: []}, 30: {70: []}}
        self.key = self.ids, 30, 80
        self.proof = [(3, 10, 99, 74), (4, 30, 80, 70)]

    def test_hints_only_from_correct_terms(self):
        prior = [(self.key, 'excluded', self.proof), (self.key, 'witness', [3]*40)]
        self.assertEqual(s.shortlist(self.choices, 99, [self.ids], prior),
                         {10: {71, 74}, 20: {72}})

    def run_screen(self, outcomes, prior=(), owner=70):
        with patch.object(s.p.s.n.m, 'challengers', return_value=(owner, {30: [80]})), \
             patch.object(s.p.q, 'build', return_value=()), \
             patch.object(s.p.q, 'strict', side_effect=outcomes) as solve, \
             patch.object(s.p.q, 'confirm') as confirm:
            self.solve, self.confirm = solve, confirm
            return list(s.screen(None, 99, self.choices, 70, [self.ids], (30,), prior))

    def test_relaxed_positive_requires_full_solve(self):
        result = self.run_screen([('witness', [0]*40), ('excluded', self.proof)])
        self.assertEqual(result[1], (self.key, 'excluded', self.proof))
        first, second = self.solve.call_args_list
        self.assertEqual(first.args[3], ())
        self.assertEqual(second.args[3], self.ids)
        for call in (first, second):
            self.assertIs(call.kwargs['endpoints'], s.p.ends)
        self.confirm.assert_called_once_with(None, 99, self.ids, 80, 70,
                                            self.proof, s.p.ends, 30)

    def test_reuse_still_needs_replay(self):
        out = self.run_screen([], [(self.key, 'excluded', self.proof)])
        self.assertEqual(out[1][1], 'reused')
        self.solve.assert_not_called()
        self.confirm.assert_called_once()

    def test_foreign_support_cannot_transfer(self):
        foreign = self.proof + [(1, 11, 99, 74)]
        out = self.run_screen([('excluded', self.proof)], [(self.key, 'excluded', foreign)])
        self.assertEqual(out[1][1], 'excluded')
        self.solve.assert_called_once()

    def test_unknown_and_mismatched_word(self):
        with self.assertRaisesRegex(ValueError, 'incomplete'):
            self.run_screen([('open', None), ('open', None)])
        with self.assertRaisesRegex(ValueError, 'leader'):
            self.run_screen([], owner=98)


class Tallies(TestCase):
    def setUp(self):
        self.groups = [tuple(range(n*10, n*10+8)) for n in range(26)]
        self.rivals = {i: list(range(n)) for i, n in zip(s.TARGETS, s.r.COUNTS[:8], strict=True)}
        self.rows = []
        for ix, a in enumerate(self.groups):
            for i, values in self.rivals.items():
                for v in values:
                    hit = ((i, v) == (748, 6) and ix not in (11, 12)
                           or (i, v) == (748, 5) and ix in (6, 8)
                           or (i, v) == (1448, 35) and ix == 15)
                    self.rows.append(((a, i, v), 'witness' if hit else 'excluded', [ix, i]))

    def check(self, groups, paths):
        if paths == s.TARGETS:
            return self.rivals, self.rows
        i, = paths
        found = {i: list(range({819: 336, 1052: 426}[i]))}
        return found, [((a, i, v), 'excluded', ()) for a in groups for v in found[i]]

    def rank(self, key):
        ix, i = key
        return self.groups[ix], 8, 10, (i,) if i else (748, 1448)

    @staticmethod
    def pair(key):
        return [(key, 'witness', (15, 0))]

    def test_distinct_paths_matter(self):
        history = s.settle(self.groups, self.check, self.rank, self.pair)
        self.assertEqual(len(history), 20944)
        self.assertEqual({a for (a, i, _), tag, z in history if i == 1052}, {self.groups[15]})

    def test_repeated_challenge_only_charges_once(self):
        counts = s.witness_controls(self.groups, self.rivals, self.rows, self.rank)
        self.assertEqual(counts, {8: 25})

    def test_rank_must_cover_each_named_group(self):
        with self.assertRaisesRegex(ValueError, 'displacement control'):
            s.witness_controls(self.groups, self.rivals, self.rows, lambda z: self.rank((1, 748)))

    def test_both_losses_must_be_scored(self):
        with self.assertRaisesRegex(ValueError, 'simultaneous loss'):
            s.settle(self.groups, self.check, self.rank, lambda key: [(key, 'witness', (15, 748))])

    def test_unprotected_second_spare_stops(self):
        def missing(groups, paths):
            found, rows = self.check(groups, paths)
            if paths == (1052,):
                rows[0] = rows[0][0], 'witness', ()
            return found, rows
        with self.assertRaisesRegex(ValueError, 'possible simultaneous loss'):
            s.settle(self.groups, missing, self.rank, self.pair)

    def test_upper_uses_physical_quarter_and_only_1448(self):
        def solve(a):
            return ('witness', [0]*40) if self.groups.index(a) in (2, 15, 17) else ('excluded', [])

        def score(a, z):
            self.assertEqual(z, [0]*24 + [1 << 26] + [0]*15)
            return 8, 8, 11, (748,)

        key = self.groups[15], 748, 6, 1448, 35
        with patch.object(s.p.k.c, 'conflict') as replay, patch.object(s.p.q, 'confirm') as confirm:
            s.upper(None, 99, 70, self.groups, solve, score,
                    lambda k: [(k, 'excluded', [(1, 1448, 35, 70)])], key)
            self.assertEqual(replay.call_count, 23)
            self.assertEqual(confirm.call_args.args[3:5], (35, 70))
            self.assertEqual(confirm.call_args.args[-1], 1448)
            self.assertFalse(confirm.call_args.kwargs)
        with patch.object(s.p.k.c, 'conflict'):
            with self.assertRaisesRegex(ValueError, 'reversed challenger|different triple'):
                s.upper(None, 99, 70, self.groups, solve, score,
                        lambda k: [(k, 'excluded', [(1, 748, 6, 70)])], key)
