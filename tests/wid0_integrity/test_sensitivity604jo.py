# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import numpy as np

import sensitivity604jo as s


class Sensitivity(TestCase):
    def test_one_digit(self):
        a = np.ones((1, 80))
        mask = s.q.cube.WIRE < 32
        x, y = s.ends((a, a, -a, 2*a, mask), 0)
        self.assertEqual(x, np.where(mask, -1, 1).tolist())
        self.assertEqual(y, np.where(mask, 2, 1).tolist())
        with self.assertRaises(ValueError):
            s.ends((a, a, -a, 2*a, s.q.cube.WIRE < 31), 0)

    def test_all_free(self):
        chosen = set(s.n.ACCESS)
        chosen |= set(sorted(set(range(1536))-chosen)[:254-len(chosen)])
        rows = [(int(i in chosen), 1) for i in range(1536)]
        self.assertEqual(set(s.eligible(1, rows)), chosen)
        for bad in (rows[:-1], [(0, 2)]+rows[1:], [(0, 1)]*1536):
            with self.assertRaises(ValueError):
                s.eligible(1, bad)

    def test_maximum(self):
        def solve(ids):
            if {0, 2} <= set(ids):
                return 'excluded', 1, None
            return 'unique', 1, [0]*40
        levels, tests, _ = s.compatible(range(5), solve)
        self.assertEqual(tests, {2: 10, 3: 7, 4: 2, 5: 0})
        self.assertEqual(levels[4], {(0, 1, 3, 4), (1, 2, 3, 4)})
        with self.assertRaises(ValueError):
            s.compatible(range(4), lambda ids: ('unknown', 1, None))

    def test_scan(self):
        rows = [(k, None, a, tuple(range(b)), -1,
                 {i: list(range(c)) for i, c in zip(s.WATCH, counts, strict=True)})
                for k, (a, b, *counts) in s.EXPECTED.items()]
        s.check_screen(rows)
        for bad in [rows[:-1], rows[1:]+[rows[1]]]:
            with self.assertRaises(ValueError):
                s.check_screen(bad)
        rows[0][-1][280].pop()
        with self.assertRaises(ValueError):
            s.check_screen(rows)

    def test_stored_outcomes(self):
        self.assertEqual({k for k, (change, r) in s.RAW.items() if change},
                         {(40126412, 8), (40126433, 5)})
        for change, result in s.RAW.values():
            old, added, lost, new, *_, same = result
            self.assertEqual(new, old+added-lost)
            self.assertTrue(same)
            if not change:
                self.assertEqual(added+lost, 0)
