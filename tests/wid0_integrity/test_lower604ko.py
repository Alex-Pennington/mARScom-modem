# SPDX-License-Identifier: GPL-3.0-or-later
from itertools import combinations
from unittest import TestCase

import lower604ko as s


class Triple(TestCase):
    # Two different weight coordinates x,y. Words 0 and 1 disagree on both.
    # Three losses require x > .7, y > .7 and x+y < 1.2.
    def setUp(self):
        self.q = s.g.q
        places = {j//2: (51*j) % 80 for j, sign in enumerate(self.q.wire(1)) if sign < 0}
        self.x, self.y = list(places.values())[:2]
        self.data = {1: ((-7, 3), (0, 0)), 2: ((0, 0), (-7, 3)), 3: ((6, -4), (6, -4))}
        self.claims = [(1, 0), (2, 0), (3, 0)]
        self.proof = [(1, i, 0, 1) for i in (1, 2, 3)]

    def ends(self, data, i):
        a, b = [0]*80, [0]*80
        (a[self.x], b[self.x]), (a[self.y], b[self.y]) = data[i]
        return a, b

    def confirm(self, claims):
        self.q.confirm_many(self.data, 0, (4,), 1, self.proof, self.ends, claims)

    def test_pairs_possible_triple_impossible(self):
        for pair, (x, y) in zip(combinations((1, 2, 3), 2), [(9, 9), (9, 1), (1, 9)], strict=True):
            for i in pair:
                a, b = self.ends(self.data, i)
                self.assertGreater((10-x)*a[self.x]+x*b[self.x]+(10-y)*a[self.y]+y*b[self.y], 0)
        self.confirm(self.claims)

    def test_relax_last_condition(self):
        # x+y < 1.8 admits x=y=.8, so the old proof must fail.
        self.data[3] = ((9, -1), (9, -1))
        with self.assertRaisesRegex(ValueError, 'no strict exclusion'):
            self.confirm(self.claims)

    def test_equality_is_inconclusive(self):
        self.data[3] = ((7, -3), (7, -3))
        with self.assertRaisesRegex(ValueError, 'no strict exclusion'):
            self.confirm(self.claims)

    def test_identity_and_direction(self):
        for claims in [self.claims[:-1], self.claims+[(1, 0)], self.claims+[(4, 0)],
                       self.claims[:-1]+[(3, 2)], self.claims[:-1]+[(3, 1)]]:
            with self.assertRaises(ValueError):
                self.confirm(claims)


class Conditional(TestCase):
    def setUp(self):
        self.ids = (1, 2)
        self.a, self.b = (self.ids, 10, 8), (self.ids, 11, 9)
        self.plan = {self.a: 12, self.b: 13}
        self.rivals = {12: [3, 4], 13: [5], 14: [6, 7]}
        self.keys = self.match(14)
        self.controls = [(*self.a, 12, 4), (*self.a, 14, 7)]
        self.rows = [(k, 'witness' if k in self.controls else 'excluded', k[3]) for k in self.keys]

    def match(self, reserve):
        return s.conditional((10, 11), [self.a, self.b], self.plan, self.rivals, self.a, reserve)

    def test_all_secondary_challenges(self):
        self.assertEqual(len(self.keys), 5)
        self.assertEqual({k[-1] for k in self.keys}, {3, 4, 5, 6, 7})

    def test_both_reserves_must_be_distinct(self):
        for bad in (10, 11, 12, 13, 1):
            with self.assertRaises(ValueError):
                self.match(bad)

    def test_triple_required(self):
        seen = []
        s.verify(self.keys, self.controls, self.rows, lambda ids, terms: seen.append(terms),
                 lambda a, lost: (3, 6, 12, [10, lost]))
        self.assertEqual(seen, [[(10, 8), (12, 4), (14, 7)]])

    def test_unexpected_gap(self):
        for rows in (self.rows[:-1], [(self.keys[0], 'open', None)]+self.rows[1:]):
            with self.assertRaises(ValueError):
                s.verify(self.keys, self.controls, rows, None, None)

    def test_both_spares_lost(self):
        with self.assertRaisesRegex(ValueError, 'control ranking'):
            s.verify(self.keys, self.controls, self.rows, None, lambda *_: (3, 6, 12, [10, 12, 14]))
