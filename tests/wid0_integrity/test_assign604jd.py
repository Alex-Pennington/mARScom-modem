# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
from itertools import product
from unittest import TestCase

import assign604jd as d


class Assignment(TestCase):
    def test_exhaustive(self):
        for choices in product([set(), {0}, {1}, {0, 1}], repeat=3):
            for cap in [1, 2]:
                assignment, subset, near = d.match(dict(enumerate(choices)), cap)
                best = 0
                for row in product(*(list(group)+[None] for group in choices)):
                    used = Counter(x for x in row if x is not None)
                    if max(used.values(), default=0) <= cap:
                        best = max(best, sum(used.values()))
                self.assertEqual(len(assignment), best)
                self.assertEqual(len(subset)-cap*len(near), 3-best)

    def test_reassignment(self):
        a, s, near = d.match({4: {4, 5}, 8: {4}}, 1)
        self.assertEqual(a, {4: 5, 8: 4})
        self.assertFalse(s or near)

    def test_local_shortage(self):
        group = {i: {1} if i < 7 else {2, 3, 4} for i in range(10)}
        a, s, near = d.match(group, 6)
        self.assertEqual((len(a), s, near), (9, set(range(7)), {1}))

    def test_reserved(self):
        choices = {i: {int(i >= 7): []} for i in range(1536)}
        a, options = d.split(0, choices)
        self.assertEqual(a, set(range(7)))
        self.assertFalse(a & options.keys())
        choices[8][0] = []
        with self.assertRaises(ValueError):
            d.split(0, choices)

    def test_invalid(self):
        for choices, cap in [({}, 6), ({0: {2}}, 0)]:
            with self.assertRaises(ValueError):
                d.match(choices, cap)
