# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
import unittest

import cw22
import cw24 as d


class CW24(unittest.TestCase):
    def test_scope(self):
        cases = set(d.roster())
        self.assertEqual(len(cases), 18)
        self.assertEqual({n for n, _ in cases}, {26130304, 26130404})
        self.assertFalse(cases.intersection(cw22.roster()))
        self.assertFalse(cases.intersection(d.cw23.roster()))
        for n in (26130304, 26130404):
            self.assertEqual({m for z, m in cases if n == z},
                             {*d.PRIMARY, 'clean', 'cut', 'other', 'null', 'nullcw'})

    def test_transfer_needs_a_matched_wrong(self):
        t = Counter(records=18, primary_EE=7, primary_WW=1, combined_stable=1,
                    attributed_stable=1, stable=1, inspected=1, base_ns=100, scan_ns=50)
        self.assertTrue(d.passed(t))
        for k in ('attributed_stable', 'combined_stable', 'stable'):
            self.assertFalse(d.passed(Counter({**t, k: 0})))
        for change in ({'records': 17}, {'primary_EE': 8}, {'extra_ns': 1}, {'rss': 65537}):
            with self.assertRaises(ValueError):
                d.passed(Counter({**t, **change}))
