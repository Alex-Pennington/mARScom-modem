# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
import unittest

import cw49 as c


class Joint(unittest.TestCase):
    def test_schedule(self):
        cases = set()
        for g, draws in enumerate(c.GROUPS):
            rows = list(c.roster(draws, not g))
            self.assertEqual(len(rows), 40 if g else 12)
            self.assertEqual(sum(first for n, m, first in rows), len(rows)//2)
            cases.update((n, m) for n, m, first in rows)
        self.assertEqual(len(cases), 92)

    def test_retry(self):
        a = c.cw36.trace('1/0/50/1/0/1/0.24/0', 0)
        b = c.cw36.trace('1/0/50/1/1/1/0.24/0', 1)
        c.admission([a], [b, b], True)
        for noise, trial in [(False, [b]), (True, []), (True, [a, b]),
                             (True, [c.cw36.trace('1/0/50/1/1/1/0.25/0', 1)])]:
            with self.assertRaises(ValueError):
                c.admission([a], trial, noise)

    def test_header(self):
        msg = bytes(15)
        r = '0 0 1 0 1 0 3 7 50 1 1 120 1 1 1 0 single-fixed '+msg.hex()
        a = c.cw36.trace('1/0/50/1/0/1/0.35/0', 1)
        c.control('lsingle', msg, ['-', r, r, 'local'], [a])
        for bad in (r.replace(' 50 ', ' 17 '), r.replace(' 120 ', ' 112 '),
                    r.replace('single-fixed', 'nine-fixed'), r[:-1]+'1'):
            with self.assertRaises(ValueError):
                c.control('lsingle', msg, ['-', bad, bad, 'local'], [a])

    def test_no_credit_for_header_only(self):
        t = Counter(records=40, rss=65536, base_ns=10, joint_ns=15, signals=16, ids_removed=1)
        self.assertFalse(c.qualify(t, 1))
        t['MMEE'] = 1
        self.assertTrue(c.qualify(t, 1))
        for field in ('joint_ns', 'rss', 'records', 'signals'):
            bad = t.copy()
            bad[field] += 1
            with self.assertRaises(ValueError):
                c.qualify(bad, 2)

    def test_trace_extent(self):
        anchor = '    if (v.size() != 40) std::abort();'
        self.assertEqual(c.trace_header(anchor), '    if (v.size() == 576) return -1;\n'+anchor)
        with self.assertRaises(ValueError):
            c.trace_header(anchor+anchor)
