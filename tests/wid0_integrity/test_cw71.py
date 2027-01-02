# SPDX-License-Identifier: GPL-3.0-or-later
from array import array
import math
import unittest

import cw36
import cw71 as c


class Timing(unittest.TestCase):
    def test_draws(self):
        rows = list(c.roster())
        self.assertEqual(len(set((n, m) for n, m, _ in rows)), 50)
        self.assertEqual(sum(a for n, m, a in rows), 25)
        for j, (_, cell, a) in enumerate(rows[:25]):
            self.assertEqual(rows[j+25], (26146404, cell, 1-a))
            self.assertEqual(a, j % 2)
        self.assertEqual([r[1] for r in rows[:3]], ['null-p', 'null-l', 'null-e'])
        self.assertFalse(any(m.endswith('cut-l') for _, m, _ in rows))

    def test_placements(self):
        wave = array('d', [0.])*31232
        for pos, start in [('l', 13952), ('e', 1920)]:
            test = wave[:]
            for i in range(1536):
                phase = .73 + math.tau*(1734+120*i/1535)*i/9600
                test[start+i] = .08*min(1, i/96, (1535-i)/96)*math.cos(phase)
            cell = 'null-'+pos
            waves = {'null-p': wave, cell: test}
            c.samples(waves, cell)
            for k in (0, start+77, start+1536):
                x = test[k]
                test[k] += 1e-7
                with self.assertRaises(ValueError):
                    c.samples(waves, cell)
                test[k] = x

    def test_cut(self):
        waves = {'lnine-p': [1.]*5000, 'lcut-p': [1.]*4444}
        c.samples(waves, 'lcut-p')
        waves['lcut-p'][-1] = .5
        with self.assertRaises(ValueError):
            c.samples(waves, 'lcut-p')

    def test_votes(self):
        for mode, count in [('lsingle', 1), ('lnine', 3), ('svotes', 9), ('scut', 1)]:
            c.signals(mode, ['0']*13+[str(count)])
            with self.assertRaises(ValueError):
                c.signals(mode, ['0']*13+[str(3 if count == 9 else 9)])

    def test_same_read(self):
        valid = cw36.trace('1/0/50/1/0/1/0.4/0', 0)
        parity_only = cw36.trace('1/0/51/0/0/1/-1/0', 0)
        other = cw36.trace('9/0/50/1/0/1/-1/162/33/0', 0)
        self.assertEqual(c.exposure([parity_only, other])['joint'], 0)
        self.assertEqual(c.exposure([valid, parity_only, other]),
                         dict(single=2, count=2, checksum=1, joint=1))
        with self.assertRaises(ValueError):
            c.exposure([valid[:6]+(-1, valid[-1])])

    def test_no_checksum_without_count(self):
        with self.assertRaises(ValueError):
            cw36.trace('1/0/50/1/0/0/0.4/1', 0)
