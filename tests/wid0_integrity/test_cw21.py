# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import cw21 as d


class CW21(unittest.TestCase):
    def test_retained_only(self):
        cases = list(d.roster())
        self.assertEqual(len(set(cases)), 17)
        self.assertEqual({n for n, m in cases if m == 'combined'}, {26129504, 26129704, 26129804})
        self.assertTrue(set(cases) <= set(d.cw19.roster()) | set(d.cw20.roster(1)))
        self.assertFalse(set(cases) & set(d.cw20.roster(0)))

    def test_two_complete_views(self):
        x = d.cw08.c.parse('0 0 1 1925 1 0 1 7 17 1 0 -1 2 3 1 8837 nine-fixed '+'41'*10)
        a = x._replace(got=b'A'*15, eom=1, end=120, blocks=4)
        compatible = d.cw08.cw07.compatible
        self.assertTrue(compatible(x, a, a))
        self.assertFalse(compatible(x, x, a))
        self.assertFalse(compatible(x, a, a._replace(end=112)))
        self.assertFalse(compatible(x, a, a._replace(got=b'A'*14+b'B')))
