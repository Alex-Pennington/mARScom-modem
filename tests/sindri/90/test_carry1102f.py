# SPDX-License-Identifier: GPL-3.0-or-later
from itertools import combinations
from unittest import TestCase

import carry1102f as c


class Split(TestCase):
    def test_line_ends(self):
        for reach in range(36):
            for more in (False, True):
                end = 35*(4+more)
                for frame in range(72):
                    f = 140-36-reach+frame
                    want = 0 if f >= end or f % 35 >= 33 else 1 << ((end-1)//35-f//35)
                    self.assertEqual(c.label(reach, frame, more), want)

    def test_carry_against_enumeration(self):
        # Check both blocks together with an independent direct convolution.
        pos = [((20*i,), (20*j,)) for i, j in ((1, 22), (7, 35), (33, 14), (34, 9))]
        for reach in (1, 9, 10, 23, 35):
            for more in (False, True):
                valid = []
                for n in range(1, 9):
                    for bits in combinations(range(8), n):
                        if bits[0] >= 4:
                            continue
                        lines = []
                        for i in range(8):
                            for tap, poly in enumerate((91, 121)):
                                if sum(j in bits and poly & (64 >> (i-j)) != 0
                                       for j in range(max(0, i-6), i+1)) % 2:
                                    f = pos[i % 4][tap][0]//20+36*(i//4)
                                    lines.append(c.label(reach, f, more))
                        if all(lines.count(j) <= 1 for j in (1, 2, 4)):
                            valid.append(bits)
                want = min(valid, key=lambda b: (b[0], len(b), b), default=None)
                self.assertEqual(c.search(list(c.costs(pos, reach, more))), want)

    def test_invalid_or_double(self):
        self.assertEqual(c.merge(1, 2), 3)
        self.assertEqual(c.merge(3, 2), 8)
        self.assertEqual(c.merge(4, 4), 8)
        with self.assertRaises(ValueError):
            c.search([(0, 1, 2, 3)])
