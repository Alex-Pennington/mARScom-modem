# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
import unittest

import cw39 as c


class ShortPrimary(unittest.TestCase):
    def test_routes(self):
        self.assertEqual(len({s for group in c.GROUPS for s in group}), 4)
        self.assertEqual(len({c.args(m) for m in c.cw30.MODES}), 12)
        self.assertEqual(c.args('briefdip'), ('combined', '01'))
        self.assertEqual(c.args('combined'), ('combined', '10'))
        self.assertEqual(c.args('briefnoise'), ('nullcw', '01'))
        self.assertEqual(c.delivery('briefdip', 'WM'), 'primary_WM')
        self.assertEqual(c.delivery('combined', 'EE'), 'extended_EE')

    def test_harm(self):
        for m, p in [('combined', 'WM'), ('briefdip', 'WW'), ('brief', 'EW'),
                     ('dual', 'EM'), ('dip', 'MW'), ('third', 'ME')]:
            with self.assertRaises(ValueError):
                c.delivery(m, p)

    def test_shared_seed(self):
        rows = {m: Counter() for m in c.cw30.MODES}
        for m in c.SIGNALS:
            rows[m][c.delivery(m, 'WM' if m == 'briefdip' else 'EE')] = 1
        self.assertTrue(c.matched(rows))
        for m in c.SIGNALS:
            self.assertFalse(c.matched(dict(rows, **{m: Counter()})))
        del rows['null']
        with self.assertRaises(ValueError):
            c.matched(rows)

    def test_limits(self):
        t = Counter(records=24, primary_EE=7, primary_WM=1, extended_EE=4, prevented=1,
                    base_ns=100, scan_ns=10, extra_ns=40, rss=65536, matched=1)
        t.update({'control_'+m: 2 for m in c.CONTROLS})
        self.assertTrue(c.passed(t))
        self.assertFalse(c.passed(Counter(dict(t, matched=0))))
        for k in ('records', 'extra_ns', 'rss', 'control_null', 'primary_EE', 'prevented'):
            with self.assertRaises(ValueError):
                c.passed(Counter(dict(t, **{k: t[k]+1})))
