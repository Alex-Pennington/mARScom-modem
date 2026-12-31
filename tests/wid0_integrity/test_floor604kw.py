# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from unittest.mock import patch

import floor604kw as f


class Controls(TestCase):
    def setUp(self):
        self.groups = [(n,) for n in range(358)]
        self.parent = [((f.v.TRIPLE, i, v), 'unprotected', None)
                       for i, v in [(748, 5), (748, 6), (1448, 35), (280, 12)]]
        self.rows = [((self.groups[n], i, v), tag, z) for n in f.v.CHILDREN
                     for (_, i, v), tag, z in self.parent]

    def check(self, history, plan):
        with patch.object(f.u.seven, 'check_double_loss', return_value=list(f.v.LIMITS)):
            f.controls(self.groups, self.parent, history, plan)

    def test_untested_path_gets_no_credit(self):
        self.check([r for r in self.rows if r[0][1] != 280], {})
        self.check(self.rows, {self.groups[318]: [(280, 819), (1500, 845)]})

    def test_challenger_identity(self):
        with self.assertRaisesRegex(ValueError, 'projected challenge'):
            self.check(self.rows[1:], {})
        with self.assertRaisesRegex(ValueError, 'individual'):
            self.check(self.rows+[((self.groups[237], 819, 1), 'reused', [])], {})

    def test_concurrent_losses_cannot_supply_a_vote(self):
        for n, pair in [(313, (280, 748)), (356, (1448, 280)), (237, (1052, 819))]:
            with self.assertRaisesRegex(ValueError, 'joint'):
                self.check(self.rows, {self.groups[n]: [pair]})

    def test_same_count_can_change_group(self):
        a = (253, 433, 547, 644, 974, 1315)
        raw = (433, 547, 644, 974, 1049, 1315)
        weights = list(range(40))
        seen = []

        def rank(z, i, word):
            seen.append(z)
            return ((a if z[24] else raw, 8, 12, (i,) if z[24] else ()), z[24] > 0)
        f.paired(a, 1500, 1, weights, rank)
        self.assertEqual([i for i in range(40) if seen[0][i] != seen[1][i]], [24])
        self.assertEqual(weights[24], 24)
        raw = a
        with self.assertRaisesRegex(ValueError, 'switch'):
            f.paired(a, 1500, 1, weights, rank)

    def test_reset_and_word_checks(self):
        for weights in ([0]*40, [1]*39):
            with self.assertRaisesRegex(ValueError, 'change'):
                f.paired((), 1500, 1, weights, None)
        with self.assertRaisesRegex(ValueError, 'switch'):
            f.paired((253,), 1500, 1, [1]*40,
                     lambda z, i, w: (((253,), 2, 2, (1500,)), False))

    def test_minimality_needs_each_deletion(self):
        def solve(a, i, word):
            return ('excluded', [1]) if a == f.SUPPORT else ('witness', [1]*40)

        def rank(z, i, word):
            return ((433, 644, 1049, 1315), 5, 8, (1500,)), True
        with patch.object(f.p.q, 'confirm') as confirm:
            f.minimal(None, 1, 2, 3, solve, rank, [(433, 974), (974, 1049)])
            self.assertEqual(confirm.call_args.args[2], f.SUPPORT)
            with self.assertRaisesRegex(ValueError, 'single deletion'):
                f.minimal(None, 1, 2, 3, solve, rank, [(433, 974)]*2)

    def test_reject_duplicate_prior(self):
        row = ((tuple(range(6)), 1500, 1), 'unprotected', None)
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            f.compare(None, None, None, [row, row], [])
