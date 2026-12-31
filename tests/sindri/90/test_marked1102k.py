# SPDX-License-Identifier: GPL-3.0-or-later
from itertools import combinations
from unittest import TestCase

import marked1102k as k


class Marked(TestCase):
    def test_copies(self):
        self.assertEqual(k.costs([((0, 1, 23, 80), (20, 49, 60, 61))], 5), [((2, 1), (0, 2))])

    def test_constrained_search(self):
        pos = [((i, 21+i), (42+i, 64+i)) for i in range(7)]
        for reach in range(3, 8):
            def valid(bits):
                frames = [j//20 for j in k.d.moved(pos, bits) if j//20 < reach-2]
                return len(frames) >= 2 and sum(f > 0 for f in frames) <= 1
            want = next((bits for n in range(1, 8) for bits in combinations(range(7), n)
                         if valid(bits)), None)
            self.assertEqual(k.shortest(pos, reach), want)

    def test_pairs(self):
        records = [((m, x, r, b), not b or not r) for m in k.MODES for x in (5, 6)
                   for r in (False, True) for b in (0, 1)]
        self.assertEqual(k.verify(records), [8, 4, 0])
        for broken in [records[:-1], records+[records[0]], [(records[0][0], False)]+records[1:]]:
            with self.assertRaises(ValueError):
                k.verify(broken)
