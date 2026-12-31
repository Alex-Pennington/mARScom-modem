# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import three604ky as t


class Triple(TestCase):
    def setUp(self):
        self.words = {366: range(3), 1500: range(13)}
        self.groups = [()] * 439 + [t.CONTROL]
        self.records = [((t.CONTROL, i, w), 'unprotected', None)
                        for i, w in ((366, 2), (1500, 5), (1500, 6), (748, 4), (1448, 6))]

    def test_retain_both_alternatives(self):
        t.preserve(self.groups, self.words, self.records, {t.CONTROL: [(366, 845)]})
        for i in range(3):
            with self.assertRaisesRegex(ValueError, 'challenge'):
                t.preserve(self.groups, self.words, self.records[:i]+self.records[i+1:], {})

    def test_no_individual_or_pair_credit(self):
        bad = self.records+[((t.CONTROL, 819, 40), 'excluded', [])]
        with self.assertRaisesRegex(ValueError, 'individual'):
            t.preserve(self.groups, self.words, bad, {})
        for pair in [(1500, 366), (748, 819), (1448, 1500)]:
            with self.assertRaisesRegex(ValueError, 'joint'):
                t.preserve(self.groups, self.words, self.records, {t.CONTROL: [pair]})

    def test_ranked_control_requires_five_losses(self):
        def rank(key, z):
            return (t.CONTROL, 8, 10, key), (True, True)
        losses = (366, 1500, 748, 1448, 819)
        t.x.reset(t.CONTROL, [0]*40, losses, rank, False)
        with self.assertRaisesRegex(ValueError, '178'):
            t.x.reset(t.CONTROL, [0]*40, losses[:-1], rank, False)

    def test_disjoint_first_credits(self):
        groups = list(range(534))
        plan = t.first_plan(groups)
        self.assertEqual(len(plan), 13)
        self.assertEqual(plan[439], [(366, 845)])
        self.assertFalse(set(plan) & {198, 201})

    def test_control_keys_require_exact_challengers(self):
        groups = [(n,) for n in range(534)]
        words = {i: range(1000) for i in t.FIRST+t.SPARES}
        records = [((groups[n], i, w), 'unprotected', None)
                   for n, cases in t.COINCIDENT.items() for a, ix, b, iy in cases
                   for i, w in [(a, ix), (b, iy)]]
        keys = t.counterexamples(groups, words, records)
        self.assertEqual(len(keys), 42)
        with self.assertRaisesRegex(ValueError, 'condition'):
            t.counterexamples(groups, words, records[1:])

    def test_missing_margin_or_pair_rejected(self):
        key = (t.CONTROL, 288, 1, 280, 2)
        with self.assertRaisesRegex(ValueError, 'joint displacement'):
            t.audit(self.groups, [key], [(key, 'witness', ())],
                    lambda k, z: ((t.CONTROL, 7, 12, (288, 280)), (True, False)))
        with self.assertRaisesRegex(ValueError, 'incomplete'):
            t.audit(self.groups, [], [], None)

    def test_one_unresolved_alternative_prevents_credit(self):
        from unittest.mock import patch
        words = {i: list(range(900)) for i in (288, 819, 1052, 296)}
        risks = {288: [11], 819: [322], 1052: [95], 296: [115, 170, 324, 434, 666]}

        def run(unresolved=False, failed=False):
            def joint(keys):
                for key in keys:
                    a, i, word, r, other = key
                    excluded = r == 296 and other not in ({666} if i == 288 else {115, 170, 666})
                    tag = 'excluded' if excluded else 'witness'
                    if unresolved and excluded:
                        tag = 'open'
                    yield key, tag, []

            def score(cs, z):
                return (t.CONTROL, 9, 11, tuple(dict(cs))), (True,)*len(cs)

            def triple(cs):
                return ('witness' if failed or cs[-1][0] == 1052 else 'excluded'), [1]
            t.final_vote(None, 2, 3, words, risks, joint, triple, score)
        with patch.object(t.p.q, 'confirm_many') as confirm:
            run()
            self.assertEqual(confirm.call_args.args[2], (1049, 1315))
            self.assertEqual(confirm.call_args.args[-1], ((288, 11), (819, 322), (296, 666)))
            with self.assertRaisesRegex(ValueError, 'unresolved'):
                run(unresolved=True)
            with self.assertRaisesRegex(ValueError, 'final vote'):
                run(failed=True)
