# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
import unittest
import cw28 as d


class CW28(unittest.TestCase):
    def test_disjoint(self):
        a, b = [set(d.roster(i)) for i in range(2)]
        self.assertEqual([len(v) for v in (a, b, a|b)], [18, 18, 36])
        self.assertEqual({n for n, _ in a|b}, {26131304, 26131404, 26131504, 26131604})
        self.assertFalse((a|b).intersection(d.cw27.roster()))
        with self.assertRaises(ValueError):
            list(d.roster(2))

    def test_missing_end_only(self):
        x = d.cw08.c.parse('0 0 1 1925 1 0 1 7 17 1 0 -1 2 3 1 8837 nine-fixed '+'41'*10)
        y = x._replace(eom=1, end=120, got=b'A'*15, blocks=4)
        v = int.from_bytes(b'A'*5, 'big')
        words = [f'0 0.7 1 0 {v} {v} {v}']*2+['0 0.21 1 1 11 12 12']
        words += [f'{i} 0.7 1 0 {v} {v} {v}' for i in (1, 2) for _ in range(3)]
        def scan(hits=8):
            return ([f'{n} {i*n//2} {n//128} {int(i*n//512<hits)}'
                     for n in (256, 512) for i in range(4096//n)] +
                    [f'activity 3 {hits*2} 16 {hits} 8', 'scan 100'])
        def predict(stock=x, a=y, b=y, stages=words, hits=8):
            return d.expected(stock, [(40, 40, a), (20, 20, b)], stages, scan(hits))
        self.assertEqual(predict(), y)
        self.assertEqual(predict(stock=y), y)
        self.assertEqual(predict(hits=7), x)
        for z in (x, y._replace(raw=19), y._replace(end=112), y._replace(got=b'B'*15)):
            self.assertEqual(predict(b=z), x)
        self.assertEqual(predict(stages=words[:-1]), x)
        with self.assertRaises(ValueError):
            predict(stages=words[:2]+['0 0.21 1 1 12 12 12']+words[3:])

    def test_require_matched_gain(self):
        t = Counter(records=18, actual_EE=7, actual_ME=1, base_ns=100, scan_ns=50)
        self.assertFalse(d.passed(t))
        t['matched_gains'] = 1
        self.assertTrue(d.passed(t))
        for change in ({'rss': 65537}, {'extra_ns': 1}, {'records': 17}, {'actual_EE': 6}):
            with self.assertRaises(ValueError):
                d.passed(Counter({**t, **change}))
