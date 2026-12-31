# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import eight604jx as x


class Eights(TestCase):
    def setUp(self):
        self.a = tuple(range(8))
        self.b = tuple(range(1, 9))
        self.c = tuple(range(2, 10))

    def test_skip_and_prune(self):
        calls = []

        def solve(ids):
            calls.append(ids)
            return [(5, 8)]

        good, bad = x.classify([self.a, self.b, self.c], {self.a}, solve)
        self.assertEqual((good, bad, calls), ([self.a], [(5, 8)], [self.b]))

    def test_no_contradiction(self):
        for used in [[], [(1, 1)], [(7,)], [(2, 9)]]:
            with self.assertRaises(ValueError):
                x.classify([self.a, self.b], {self.a}, lambda _: used)

    def test_set_membership(self):
        for groups in [[self.b], [self.a, self.a], [self.a, self.c[::-1]]]:
            with self.assertRaises(ValueError):
                x.classify(groups, {self.a}, None)
        self.assertLess(set(x.AT_RISK), set(x.w.s.KNOWN))
