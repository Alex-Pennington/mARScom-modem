# SPDX-License-Identifier: GPL-3.0-or-later
from array import array
import unittest

import cw14
import cw15 as d


class CW15(unittest.TestCase):
    def test_seed_split(self):
        used = {n for g in (0, 1) for n, m in cw14.roster(g)}
        for g, seeds in enumerate(({26128704, 26128804}, {26128904, 26129004})):
            cases = list(d.roster(g))
            self.assertEqual({n for n, m in cases}, seeds)
            self.assertEqual(len(set(cases)), 18)
            self.assertTrue(used.isdisjoint(seeds))
            used.update(seeds)

    def test_isolation(self):
        x = d.cw08.c.parse('0 0 1 1925 1 0 1 7 17 1 1 120 4 3 1 8837 nine-fixed '+'41'*15)
        y = x._replace(got=b'A'*10+b'B'*5)
        rows = dict(dual=x, third=y, marker=x, both=y)
        self.assertTrue(d.isolated(rows, x.got))
        miss = x._replace(eom=0, end=-1)
        self.assertTrue(d.isolated(dict(rows, marker=miss), x.got))
        for bad in (dict(dual=y), dict(marker=y), dict(marker=miss._replace(got=b'A'*10)),
                    dict(third=x), dict(third=y._replace(end=112)),
                    dict(third=y._replace(got=b'B'*15))):
            self.assertFalse(d.isolated({**rows, **bad}, x.got))

    def test_pulse(self):
        w = {k: array('d', [0.])*31232 for k in d.PRIMARY}
        with self.assertRaisesRegex(ValueError, 'chirp mismatch'):
            d.verify_pulse(w)
        for i, m in enumerate(('third', 'marker')):
            j = d.START+100+i*d.WIDTH
            w[m][j] = w['both'][j] = 1.
        d.verify_pulse(w)
        w['marker'][j] = w['both'][j] = 2.
        with self.assertRaisesRegex(ValueError, 'chirp mismatch'):
            d.verify_pulse(w)
        w['third'][0] = 1.
        with self.assertRaisesRegex(ValueError, 'leakage'):
            d.verify_pulse(w)
