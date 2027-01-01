# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
from unittest.mock import patch
import unittest

import cw50 as c


class Scope(unittest.TestCase):
    @patch('cw48.observe')
    def test_shadow_only(self, observe):
        raw = ['-']*6+['observe 12 12 0 0 8']
        observe.return_value = raw[:6]
        for m in ('third', 'combined'):
            self.assertEqual(c.observed(1, m, raw, [], b''), (True, raw[:6]))
        for n,m in ((0,'third'), (1,'cut'), (1,'nullcw'), (1,'clean')):
            with self.assertRaises(ValueError):
                c.observed(n, m, raw, [], b'')
        observe.return_value = raw
        with self.assertRaises(ValueError):
            c.observed(1, 'third', raw, [], b'')

    def test_limits(self):
        t = Counter(base_ns=100, scan_ns=25, extra_ns=25, rss=65536)
        c.budget(t)
        for k in ('rss','scan_ns','extra_ns'):
            with self.assertRaises(ValueError):
                c.budget(t+Counter({k:1}))
