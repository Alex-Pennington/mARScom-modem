# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter, defaultdict
import unittest

import alternate609 as m


def row(old, new):
    a = [1,1,1,960,2,0,0,0,100,120,0,0,1000]
    return [list(m.cases())[0], 'ab'*32, '00'*120,
            [[a, old, [1,0,0,0,0]], [a.copy(), new, [1,1,1,1,int(old!=new)]]]]


class TestLong(unittest.TestCase):
    truth = '00'*120
    bad = '00'*71+'01'+'00'*48

    def test_design(self):
        cases = list(m.cases())
        self.assertEqual(len(cases), 24)
        self.assertEqual({x[0] for x in cases}, set(range(26123700,26123709)))
        self.assertEqual(Counter(x[2] for x in cases), {'01':12, '10':12})
        for i in range(5):
            block = cases[4*i:4*i+4]
            self.assertEqual({x[0] for x in block}, {26123700+i})
            self.assertEqual({m.settings(x) for x in block},
                             {(-5,h,p) for h in (-75,75) for p in (-100,100)})
        self.assertEqual([m.settings(x) for x in cases[-4:]],
                         [(8,-75,-100),(8,75,100),(-5,-75,-100),(-5,75,100)])

    def test_votes(self):
        self.assertEqual(m.evaluate(row(self.bad,self.truth))[0], 'WE')
        self.assertEqual(m.evaluate(row(self.truth,self.bad))[0], 'EW')
        for i in range(4):
            r = row(self.bad,self.truth)
            r[-1][1][2][i] = 0
            with self.assertRaises(ValueError):
                m.evaluate(r)
        r = row(self.bad,self.truth)
        r[-1][1][0][3] = 952
        with self.assertRaisesRegex(ValueError, 'endpoint'):
            m.evaluate(r)

    def test_position(self):
        for i in (72,100,119):
            with self.assertRaisesRegex(ValueError, 'outside'):
                m.evaluate(row(self.truth, '00'*i+'01'+'00'*(119-i)))
        with self.assertRaisesRegex(ValueError, 'earlier marker'):
            m.evaluate(row('00'*72+'a5b2'+'00'*46, '00'*70+'4b65a5b2'+'00'*46))
        r = row(self.bad, self.bad)
        for arm in r[-1]:
            arm[0][2:4] = [0,-1]
        with self.assertRaisesRegex(ValueError, 'exposure'):
            m.evaluate(r)

    def test_gate(self):
        p = dict(stress=Counter(WE=1, EE=19), high=Counter(EE=2), null=Counter(MM=2))
        c = defaultdict(Counter)
        self.assertIn('inconclusive', m.decision(p,c))
        c['signal']['exposed_exact'] = 1
        self.assertEqual(m.decision(p,c), 'preliminary pass')
        c['all']['wrong_change'] = m.evaluate(row(self.bad,'01'+'00'*119))[1]['wrong_change']
        self.assertIn('damage', m.decision(p,c))
        c['all']['wrong_change'] = 0
        p['stress'] = Counter(EE=18, WE=1, EW=1)
        self.assertIn('damage', m.decision(p,c))
        p['stress'] = Counter(EE=20)
        self.assertIn('stop', m.decision(p,c))
        p['null'] = Counter(MM=1, WW=1)
        self.assertIn('control', m.decision(p,c))
