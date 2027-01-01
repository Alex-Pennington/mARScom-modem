# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
import unittest

import cw22 as d


class CW22(unittest.TestCase):
    def test_held_out(self):
        old = set(d.cw19.roster()) | set(d.cw21.roster())
        for group in range(3):
            old.update(d.cw21.cw20.roster(group))
        self.assertFalse(set(d.roster()) & old)
        self.assertEqual(len(set(d.roster())), 18)

    def test_no_inactive_pass(self):
        t = Counter(records=18, scan_ns=1, extra_ns=1, base_ns=4, rss=65536)
        self.assertFalse(d.passed(t))
        t.update(inspected=1, dual_exact=1, combined_exact=1)
        self.assertTrue(d.passed(t))
        self.assertFalse(d.passed(t+Counter(inspected=1)))
        with self.assertRaises(ValueError):
            d.passed(t+Counter(scan_ns=1))
