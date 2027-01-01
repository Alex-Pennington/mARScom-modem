# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import cw06 as d


class CW06(unittest.TestCase):
    def setUp(self):
        self.x = d.c.parse('0 0 1 1944 1 0 1 7 17 1 0 -1 2 3 1 8856 nine-fixed '+'41'*10)
        self.a = self.x._replace(eom=1, end=112, got=b'A'*14, blocks=4)

    def test_common_bytes(self):
        self.assertTrue(d.compatible(self.x, self.a, self.a))
        self.assertTrue(d.compatible(self.x._replace(got=b'A'*14+b'B'*6), self.a, self.a))
        for y in [self.a._replace(eom=0), self.a._replace(end=113),
                  self.a._replace(got=b'B'+b'A'*13), self.a._replace(got=b'')]:
            self.assertFalse(d.compatible(self.x, self.a, y))
            self.assertFalse(d.compatible(self.x, y, y))

    def test_words(self):
        truth = b'A'*14
        ref = (truth+bytes.fromhex('4b65a5b2')).ljust(20, b'\0')
        lines = []
        for k in range(0, 20, 5):
            word = int.from_bytes(ref[k:k+5], 'big')
            lines.append(f'0 0.4 1 0 {word^3} {word^1} {word}')
        rows = d.trace(lines, truth, [self.a, self.x._replace(blocks=0, got=b''),
                                      self.x._replace(blocks=0, got=b'')])
        self.assertEqual(rows[3][-1], [2, 1, 0])
        for last in ('0 0.4 1 0 0 0 0', '0 0.1 0 0 0 0 0'):
            with self.assertRaises(ValueError):
                d.trace(lines[:3]+[last], truth, [self.a]*3)

    def test_activity(self):
        line = '4 8 0 0 1 0 1 7 17 1 0 -1 0 0 0 -1 - -'
        self.assertTrue(d.alternative(line)[2].attempt)
        with self.assertRaises(ValueError):
            d.alternative('3'+line[1:])

    def test_roster(self):
        groups = [list(d.roster(g)) for g in range(3)]
        self.assertEqual(list(map(len, groups)), [6, 22, 22])
        self.assertEqual(set(groups[0]), set(d.WAVES))
        self.assertEqual(len(set(sum(groups, []))), 50)
