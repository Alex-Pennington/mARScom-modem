# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
import unittest

import cw18 as d
import cw16


class CW18(unittest.TestCase):
    def test_roster(self):
        cases = list(d.roster())
        self.assertEqual(len(set(cases)), 18)
        self.assertEqual({n for n, m in cases}, {26129304, 26129404})
        previous = set(cw16.roster(1)) | set(d.cw15.roster(1))
        self.assertTrue(previous.isdisjoint(cases))

    def test_confirmed_local_evidence(self):
        rows = [f'256 {128*j} 3 {int(j<15)}' for j in range(39)]
        rows += [f'512 {256*j} 6 {int(j<8)}' for j in range(20)]
        rows += ['activity 3 15 39 8 20', 'scan 1']
        self.assertEqual(d.evidence(rows)[:3], (3, 8, False))
        rows[-2] = 'activity 1 15 39 8 20'
        with self.assertRaisesRegex(ValueError, 'confirmation'):
            d.evidence(rows)
        self.assertEqual(d.evidence(['activity 0 0 0 0 0', 'scan 2'])[:3], (0, 0, False))

    def test_required_transfer(self):
        c = Counter(records=18, base_ns=10, scan_ns=2, extra_ns=3, rss=65536, detected=6)
        self.assertTrue(d.accepted(c))
        self.assertFalse(d.accepted(c+Counter(false=1)))
        self.assertFalse(d.accepted(c-Counter(detected=1)))
        for k in ('records', 'extra_ns', 'scan_ns', 'rss'):
            with self.assertRaises(ValueError):
                d.accepted(c+Counter({k: 1}))
