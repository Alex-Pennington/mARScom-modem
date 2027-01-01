# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
import unittest

import cw32 as d


class CW32(unittest.TestCase):
    def test_disjoint(self):
        s, a, b = [set(d.roster(g)) for g in range(3)]
        self.assertEqual([len(x) for x in (s, a, b, s|a|b)], [6, 24, 24, 54])
        self.assertEqual(s, {(26132204, m) for m in d.PINS30})
        self.assertLess(s, set(d.cw30.roster(0)))
        old = {n for run in (d.cw30, d.cw29) for group in run.GROUPS for n in group}
        self.assertFalse(old & {n for n, m in a|b})
        self.assertFalse({n for n, m in a} & {n for n, m in b})

    def test_both_durations_required(self):
        t = Counter(records=6, primary_EE=3, primary_WM=1, short_EE=1, short_WM=1,
                    selected_wrong=2, base_ns=100, scan_ns=40, extra_ns=10, rss=65536)
        self.assertTrue(d.passed(t, 0))
        for p in ('short_', 'primary_'):
            v = t.copy()
            v[p+'WM'], v[p+'WW'] = 0, 1
            self.assertFalse(d.passed(v, 0))
        for delta in (dict(scan_ns=41), dict(rss=65537), dict(primary_WM=0), dict(selected_wrong=1)):
            v = t.copy()
            for k, n in delta.items():
                v[k] = n
            with self.assertRaises(ValueError):
                d.passed(v, 0)

    def test_no_credit_from_short(self):
        t = Counter(records=24, primary_EE=7, primary_MM=1, short_EE=3, short_WM=1,
                    base_ns=40, scan_ns=5, extra_ns=5, rss=20000)
        self.assertFalse(d.passed(t, 1))
        t['primary_MM'], t['primary_WM'] = 0, 1
        self.assertTrue(d.passed(t, 2))
        t['primary_WM'], t['primary_EM'] = 0, 1
        with self.assertRaises(ValueError):
            d.passed(t, 2)

    def test_signature(self):
        rows = ['ff 9', 'stock', 'test', 'shadow', 'shadow', '0 1', '1 2', 'local 2', '0 1']
        logs = ['bin', 'activity', 'scan 99']
        token = d.signature(rows, logs)
        self.assertEqual(token, d.signature(['ff 8']+rows[1:], logs[:-1]+['scan 1']))
        for i in (0, 1, 5):
            altered = rows.copy()
            altered[i] = '0 3'
            self.assertNotEqual(token, d.signature(altered, logs))
        self.assertNotEqual(token, d.signature(rows, ['alt']+logs[1:]))
