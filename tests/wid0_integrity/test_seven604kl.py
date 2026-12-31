# SPDX-License-Identifier: GPL-3.0-or-later
"""Analytic controls independent of the selected receiver paths."""
from unittest import TestCase
from unittest.mock import patch

import seven604kl as s


class Transfer(TestCase):
    # For words 0 and 1, all differing signs favor 0 on positive values.
    # With constant endpoints every comparison uses the same weighted
    # mean x of the paired interpolation weights at differing positions.
    @staticmethod
    def endpoints(data, i):
        a, b = data[i]
        return [a]*80, [b]*80

    def check(self, second, previous=()):
        data = ((1, -3), second)
        # Isolate the two inequalities. Only the challenger list is synthetic.
        with patch.object(s.g.s.n.m, 'challengers', return_value=(1, {1: [0]})):
            scan = s.six.certificates(data, 0, {0: {1: None}, 1: {1: None}},
                                      1, [(0,)], (1,), previous, endpoints=self.endpoints)
            self.assertEqual(next(scan), {1: [0]})
            return list(scan)

    def test_separated_regions(self):
        # Path 0 requires x < 1/4 and path 1 requires x > 3/4.
        rows = self.check((-3, 1))
        self.assertEqual(rows[0][1], 'excluded')
        self.assertEqual(self.check((-3, 1), rows)[0][1], 'reused')

    def test_changed_endpoint_invalidates_old_exclusion(self):
        # At x = 1/5 both prefer 0 on the new domain.
        rows = self.check((-3, 1))
        with self.assertRaisesRegex(ValueError, 'no strict exclusion'):
            self.check((-1, 7), rows)
        self.assertEqual(self.check((-1, 7))[0][1], 'unprotected')

    def test_boundary_is_conservative(self):
        # x = 1/4 makes both differences zero. The relaxed check cannot
        # use a zero margin to credit a vote.
        self.assertEqual(self.check((-1, 3))[0][1], 'unprotected')


class Projection(TestCase):
    def test_inherited_only_once(self):
        a, b = (1, 2), (1, 3)
        calls = []

        def solve(ids):
            calls.append(ids)
            return 'witness', [12]

        extra, scores, direct = s.e.partition(None, None, [a, b], {a}, solve,
                                               lambda ids, z: tuple(z))
        self.assertEqual(calls, [b])
        self.assertEqual((extra, scores, direct), ([], {b: (12,)}, 0))

    def test_open_must_stop(self):
        with self.assertRaisesRegex(ValueError, 'unresolved'):
            s.e.partition(None, None, [(1, 2)], set(), lambda a: ('open', None), None)

    def test_only_supersets_of_conflicts_are_pruned(self):
        groups = [(1, 2, 3), (1, 2, 4), (1, 4, 5)]
        calls = []

        def solve(a):
            calls.append(a)
            return ('excluded', []) if a == groups[0] else ('witness', [7])

        with patch.object(s.b, 'reduce_proof', return_value=[(1, 2)]) as reduced:
            extra, scores, direct = s.e.partition(None, None, groups, set(), solve,
                                                   lambda ids, z: z[0])
        self.assertEqual(calls, [groups[0], groups[2]])
        self.assertEqual((extra, scores, direct), ([(1, 2)], {groups[2]: 7}, 1))
        self.assertIs(reduced.call_args.kwargs['endpoints'], s.h.ends)


class DoubleLoss(TestCase):
    def setUp(self):
        self.eight = tuple(range(8))
        self.groups = list(s.combinations(self.eight, 7))
        self.earlier = [((self.eight, j, v), 'unprotected', None)
                        for j, v in [(748, 12), (1448, 14)]]
        self.rows = [((a, j, v), tag, None) for a in self.groups
                     for (_, j, v), tag, _ in self.earlier]

    def check(self, plan):
        return s.check_double_loss(self.eight, self.groups, self.earlier, self.rows, plan)

    def test_unrelated_pair(self):
        self.assertEqual(self.check({self.groups[1]: [(748, 280)]}), list(range(8)))

    def test_pair_reversed(self):
        with self.assertRaisesRegex(ValueError, 'simultaneous'):
            self.check({self.groups[-1]: [(1448, 748)]})

    def test_different_word_on_same_path(self):
        self.rows[0] = ((self.groups[0], 748, 13), 'unprotected', None)
        with self.assertRaisesRegex(ValueError, 'observed'):
            self.check({})

    def test_missing_subset(self):
        self.groups.pop()
        with self.assertRaisesRegex(ValueError, 'projected subset'):
            self.check({})

    def test_missing_parent(self):
        self.earlier.pop()
        with self.assertRaisesRegex(ValueError, 'control'):
            self.check({})
