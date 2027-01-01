# SPDX-License-Identifier: GPL-3.0-or-later
from dataclasses import replace
import math
import unittest

import cw41 as c


class Separation(unittest.TestCase):
    def test_roster(self):
        seeds = sum(c.GROUPS, ())
        self.assertEqual(len(set(seeds)), 4)
        self.assertFalse(set(seeds).intersection(sum(c.cw40.GROUPS, ())))
        self.assertFalse(set(seeds).intersection(range(26136004, 26136804, 100)))
        self.assertEqual(len(set(c.MODES)), 15)
        self.assertEqual(len(c.SIGNALS), 8)

    def test_locality(self):
        w = {m: [0.0]*31232 for m in ('brief', 'briefdip', 'briefnoise', 'null')}
        j = 19200
        w['briefnoise'][j] = math.cos(2.92+math.tau*(1638+120*j/31231)*j/9600)
        for m, k in zip(c.SPLIT, ('brief', 'briefdip', 'briefnoise'), strict=True):
            w[m] = w[k].copy()
            for i in range(c.LO, c.HI):
                w[m][i] += c.tone(i)
        c.separated(w)
        for i in (c.LO-1, c.LO+100, c.HI, 19100, 24192):
            original = w['splitdip'][i]
            w['splitdip'][i] = original+0.01
            with self.assertRaises(ValueError):
                c.separated(w)
            w['splitdip'][i] = original

    def test_runs(self):
        records = [f'{n} {i*256} {n//128} 1' for n in (256, 512) for i in range(10)]
        self.assertEqual(c.run_length(records+['',''], 0, 0, 2304), 8)
        records[14] = '512 1024 4 0'
        self.assertEqual(c.run_length(records+['',''], 0, 0, 2304), 4)

    def test_pairing(self):
        r = {k: c.Evidence('EE', False, 0, 0, None) for k in c.SIGNALS}
        r['briefdip'] = c.Evidence('MM', False, 8, 7, ('same',))
        r['combined'] = c.Evidence('ME', True, 9, 10, ('full',))
        r['splitdip'] = c.Evidence('ME', True, 8, 8, ('same',))
        self.assertTrue(c.contrast(r))
        for k, change in [('splitdip', dict(signature=('different',))), ('briefdip', dict(active=True)),
                          ('combined', dict(pair='MM')), ('splitdip', dict(early_run=7)),
                          ('briefdip', dict(weak_run=7)), ('briefdip', dict(early_run=8)),
                          ('third', dict(pair='ME')), ('splitdip', dict(active=False))]:
            self.assertFalse(c.contrast({**r, k: replace(r[k], **change)}))
        del r['dip']
        with self.assertRaises(ValueError):
            c.contrast(r)
