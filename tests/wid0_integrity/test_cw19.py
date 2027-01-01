# SPDX-License-Identifier: GPL-3.0-or-later
from array import array
import unittest

import cw19 as d


class CW19(unittest.TestCase):
    def test_roster(self):
        self.assertEqual(len(set(d.roster())), 18)
        self.assertEqual({n for n, m in d.roster()}, {26129504, 26129604})
        self.assertFalse(set(d.roster()) & set(d.cw18.roster()))

    def test_inputs(self):
        w = {m: array('d', [0.])*31232 for m in (*d.PRIMARY, 'null', 'nullcw')}
        j = 20000
        w['dual'][j], w['null'][j] = 1., .5
        w['dip'][j] = .5+.5*10**(-.4)
        w['third'][j], w['combined'][j], w['nullcw'][j] = 2., 1.+w['dip'][j], 1.5
        d.verify_inputs(w)
        for m, i in (('null', j), ('dip', j), ('combined', j), ('third', 24192)):
            w[m][i] += .1
            with self.assertRaises(ValueError):
                d.verify_inputs(w)
            w[m][i] -= .1

    def test_attribution(self):
        x = d.cw08.c.parse('0 0 1 1925 1 0 1 7 17 1 1 120 4 3 1 8837 nine-fixed '+'41'*15)
        y = x._replace(got=b'A'*10+b'B'*5)
        r = dict(dual=x, dip=x, third=x, combined=y)
        self.assertTrue(d.attributed(r, x.got))
        for z in (x, y._replace(end=112), y._replace(got=b'B'*15), y._replace(eom=0, end=-1)):
            self.assertFalse(d.attributed(dict(r, combined=z), x.got))
        for m in d.PRIMARY[:-1]:
            self.assertFalse(d.attributed({**r, m: y}, x.got))
