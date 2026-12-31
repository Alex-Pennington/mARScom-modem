# SPDX-License-Identifier: GPL-3.0-or-later
from itertools import combinations
from unittest import TestCase

import phase1102e as e


class Phase(TestCase):
    def test_unequal_tap_exposure(self):
        # Direct support enumeration across a small synthetic block.
        pos = [((40*i,), (40*i+20,)) for i in range(6)]
        supports = [e.d.moved(pos, bits) for n in range(1, 7)
                    for bits in combinations(range(6), n)]
        for r, (v, bits) in e.profile(pos).items():
            def count(row):
                return sum(p < 20*(r-2) for p in row)
            self.assertTrue(bits)
            self.assertEqual(count(e.d.moved(pos, bits)), v)
            self.assertEqual(v, min(map(count, supports)))

    def test_missing_and_nonmonotone(self):
        rows = {i: (int(i >= 11)+int(i >= 15), ()) for i in range(1, 36)}
        self.assertEqual(e.thresholds(rows), (11, 15))
        for bad in [dict(rows, **{'0': (0, ())}), rows | {16: (1, ())},
                    {i: rows[i] for i in range(2, 36)}, {i: (0, ()) for i in rows}]:
            with self.assertRaises(ValueError):
                e.thresholds(bad)

    def test_both_edges(self):
        self.assertEqual(set(e.EXPECTED), {(m, r) for m, pair in e.BREAKS.items() for r in pair})
        for (mode, high), ((a, b), (c, d)) in e.EXPECTED.items():
            self.assertEqual(a, e.BREAKS[mode].index(high))
            self.assertTrue(c > a and b == d and b >= 2)
            if a == 1:
                self.assertEqual(c, 2)
