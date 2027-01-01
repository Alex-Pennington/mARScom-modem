# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
import unittest

import cw38 as c


class SelectedVeto(unittest.TestCase):
    def test_pairs(self):
        self.assertEqual(tuple(c.PAIRS), c.cw30.MODES[:6])
        self.assertEqual(len({h for pair in c.PAIRS.values() for h in pair}), 12)
        for pair in c.PAIRS.values():
            for h in pair:
                self.assertEqual(len(bytes.fromhex(h)), 32)

    def test_pass(self):
        t = Counter(records=6, primary_EE=4, short_EE=1, short_WM=1, base_ns=10,
                    extra_ns=4, scan_ns=1, rss=3000)
        self.assertTrue(c.passed(t))
        self.assertFalse(c.passed(Counter(dict(t, short_WM=0, short_WW=1))))
        for bad in (dict(primary_EE=3), dict(records=5), dict(scan_ns=2), dict(rss=65537)):
            with self.assertRaises(ValueError):
                c.passed(Counter(dict(t, **bad)))
