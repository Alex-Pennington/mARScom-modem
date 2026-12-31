# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import samples1102h as s


class Samples(TestCase):
    def setUp(self):
        self.records = []
        for n in s.w.LENGTHS:
            for plain in (False, True):
                for name in s.w.CASES:
                    for nf in (35*n-1, 35*n):
                        for width in (nf//n, 36):
                            data = (0,)*(n-2)+s.expected(name, width, plain)
                            rows = [('real' if x < 2 else 'NOT REAL', 0, x) for x in data]
                            self.records.append(((n, plain, name, nf, width), rows))

    def test_pairs(self):
        totals = s.verify(self.records)
        for plain in (False, True):
            self.assertEqual(totals[plain, False, 'accepted'], 6)
            self.assertEqual(totals[plain, True, 'accepted'], 0)
            for physical in (False, True):
                self.assertEqual(totals[plain, physical, 'exact'], 6)

    def test_incomplete(self):
        for records in (self.records[1:], self.records+self.records[:1]):
            with self.assertRaises(ValueError):
                s.verify(records)

    def test_probe_and_credit(self):
        for bad in [('real', 1, 0), ('real', 0, 1), ('NOT REAL', 0, 0)]:
            self.records[0][1][0] = bad
            with self.assertRaises(ValueError):
                s.verify(self.records)
