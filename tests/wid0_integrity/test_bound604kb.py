# SPDX-License-Identifier: GPL-3.0-or-later
from itertools import combinations
from unittest import TestCase

import bound604kb as b


class Bounds(TestCase):
    def test_cross_check(self):
        paths = tuple(range(8))
        conflicts = [(0, 2), (0, 3), (1, 2, 5), (2, 6, 7), (1, 4, 5), (1, 4, 7), (3, 7)]
        for m in range(len(conflicts)+1):
            cuts = conflicts[:m]
            good = {ids for n in range(1, 9) for ids in combinations(paths, n)
                    if not any(set(k) <= set(ids) for k in cuts)}
            self.assertEqual(set(b.survivors(paths, cuts, 1)), good)
            maximum = max(map(len, good))
            for n in range(m+1):
                def solve(ids):
                    bad = [x for x in cuts if set(x) <= set(ids)]
                    return (bad, None) if bad else ([], [0])
                hi, witness, _, _ = b.search(paths, 1, cuts[:n], solve, 10)
                self.assertEqual(hi, maximum)
                self.assertIn(witness[0], good)

    def test_stop_before_claim(self):
        self.assertEqual(b.search((1, 2, 3), 1, [], None, 0)[:2], (3, None))
        self.assertEqual(b.search((1, 2, 3), 2, [(1, 3)], None, 1)[:2], (2, None))

    def test_invalid(self):
        for used, weights in [([], None), ([(2, 3)], None), ([(1, 2)], [1]), ([(1, 1)], None)]:
            with self.assertRaises(ValueError):
                b.search((1, 2), 1, [], lambda _: (used, weights), 2)

    def test_reject_wrong_domain(self):
        with self.assertRaises(ValueError):
            b.scalar_screen(None, None, None, None, set(b.k.BEFORE), set(b.k.PATHS))
