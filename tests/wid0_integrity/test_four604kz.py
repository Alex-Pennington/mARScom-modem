# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
from itertools import combinations
from unittest import TestCase

import four604kz as f


class Four(TestCase):
    def setUp(self):
        self.words = {i: range(900) for i in (845, 748, 1448, 819, 296)}
        self.rows = [((f.FOCUS, i, v), 'unprotected', None)
                     for i, v in ((845, 72), (748, 6), (1448, 13), (1448, 23))]
        self.groups = [(n, 800, 900, 1000) for n in range(772)]
        self.old = [(((845, 30), (748, 2)), (self.groups[n], 8, 10, (845, 748)))
                    for n in [433]*4 + [447]*3]
        self.old.append((((819, 322), (296, 666)), (self.groups[713], 64, 448, (819, 296))))

    def test_distinct_votes(self):
        self.assertEqual(len(f.PAIRS), 8)
        self.assertEqual(sum(map(len, f.PAIRS.values())), 9)
        for pairs in f.PAIRS.values():
            self.assertEqual(len(set().union(*pairs)), 2*len(pairs))

    def test_complete_product(self):
        need = Counter({f.FOCUS: 1})
        keys = f.six.joint_keys(need, self.rows, {f.FOCUS: [(845, 1448)]})
        self.assertEqual(keys, [(f.FOCUS, 845, 72, 1448, v) for v in (13, 23)])
        with self.assertRaises(ValueError):
            f.g.verify_joint(keys, [(keys[0], 'excluded', ())])

    def test_cannot_reuse_path(self):
        with self.assertRaisesRegex(ValueError, 'overlapping'):
            f.six.joint_keys({f.FOCUS: 2}, self.rows, {f.FOCUS: [(845, 748), (748, 1448)]})

    def test_prior_controls(self):
        f.protect_controls(self.groups, self.words, [], {}, self.old)
        with self.assertRaisesRegex(ValueError, 'missing'):
            f.protect_controls(self.groups, self.words, [], {}, self.old[:-1])
        self.old[-1] = (((819, 322), (296, 665)), self.old[-1][1])
        with self.assertRaisesRegex(ValueError, '819'):
            f.protect_controls(self.groups, self.words, [], {}, self.old)

    def test_no_prior_loss_credited(self):
        a = self.groups[713]
        for rows, plan in [
            ([((a, 819, 322), 'excluded', ())], {}),
            ([((a, 819, 321), 'unprotected', None)], {}),
            ([], {a: [(296, 819)]}),
        ]:
            with self.assertRaises(ValueError):
                f.protect_controls(self.groups, self.words, rows, plan, self.old)

    def test_all_nonempty_subsets(self):
        for ix, maximal in [(13, [{407}, {253, 530}]), (23, [{253, 407}, {253, 530}])]:
            for size in range(1, 5):
                for a in combinations(f.FOCUS, size):
                    self.assertEqual(f.excludes(a, ix), not any(set(a) <= b for b in maximal))
        for a, ix in [((), 13), ((999,), 13), (f.FOCUS, 35)]:
            with self.assertRaises(ValueError):
                f.excludes(a, ix)

    @staticmethod
    def results(keys):
        return [(key, 'excluded' if key[0] != f.FOCUS and f.excludes(key[0], key[-1])
                 else 'witness', ()) for key in keys]

    @staticmethod
    def score(key, z):
        a, i, _, j, _ = key
        return (a, 8, 12, (i, j)), (True, True)

    def test_controls_complete(self):
        f.controls(self.words, self.rows, self.results, self.score)
        with self.assertRaisesRegex(ValueError, 'different focus'):
            f.controls(self.words, self.rows[:-1], self.results, self.score)

    def test_control_rejections(self):
        for joint in [lambda k: self.results(k)[:-1],
                      lambda k: self.results(k)+self.results(k[:1]),
                      lambda k: [(v, 'open', ()) for v in k],
                      lambda k: self.results(k[:2])+[(k[2], 'witness', ())]]:
            with self.assertRaises(ValueError):
                f.controls(self.words, self.rows, joint, self.score)

    def test_positive_margin_and_actual_group(self):
        for ids, signs in [((), (True, True)), (f.FOCUS, (True, False))]:
            with self.assertRaisesRegex(ValueError, 'invalid ranked'):
                f.controls(self.words, self.rows, self.results,
                           lambda k, z: ((ids, 7, 10, (845, 748)), signs))
