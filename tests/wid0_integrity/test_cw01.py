# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

import cw01 as m


class TestCW(unittest.TestCase):
    def test_design(self):
        a, b = list(m.cases()), list(m.cases(26124200))
        self.assertEqual(b, [[s+100, k, o] for s, k, o in a])
        self.assertEqual(len({(s, k) for s, k, _ in a+b}), 60)
        for order in ('01', '10'):
            self.assertEqual(Counter(k for _, k, o in a if o == order),
                             dict(cw=4, dual=4, sweep=4, clean=1, null=1, nullcw=1))

    def test_fit_and_bypass(self):
        src = r"""
#include "cw01.h"
#include <cassert>
int main(){
    for(size_t n:{17777u,32768u}){
        std::vector<double> x(n),y=x;
        assert(cw01::subtract(x,y)==0 && y==x);
        for(double f:{249.32,886.13,2015.72,3101.3}){
            for(size_t i=0;i<n;++i) x[i]=.7*cos(.31+cw01::tau*f*i/9600);
            y=x;
            int z=cw01::subtract(x,y);
            if(f<300 || f>2700){assert(z==0 && y==x);continue;}
            assert(std::abs(f-z*.001)<.003);
            double e=0;
            for(double t:y)e+=t*t;
            assert(e/n<1e-6);
            for(size_t i=n/2;i<n;++i)x[i]=.07*sin(cw01::tau*1585*i/9600);
            y=x;
            assert(cw01::subtract(x,y)==0 && y==x);
        }
    }
}
"""
        with TemporaryDirectory() as td:
            exe = Path(td)/'check'
            subprocess.run(['g++', '-std=c++17', '-O2', '-I'+str(Path(m.__file__).parent),
                            '-x', 'c++', '-', '-o', exe], input=src, text=True,
                           timeout=20, check=True)
            subprocess.run([exe], cwd=td, check=True, timeout=5)

    def test_transitions(self):
        t = '00'*15
        a = [1, 1, 1, 120, 4, 0, 0, 0, 10, 10, 0, 0, 20]
        row = [next(m.cases()), 'ab'*32, t, [[a, '01'+t[2:], [0]], [a.copy(), t, [501370]]]]
        self.assertEqual(m.evaluate(row)[0], 'WE')
        row[3][0][0] = [1, 0, 0, -1]+a[4:]
        self.assertEqual(m.evaluate(row)[0], 'ME')
        self.assertFalse(m.evaluate(row)[1]['fragment'])
        row[3][1][0] = [1, 0, 0, -1]+a[4:]
        self.assertTrue(m.evaluate(row)[1]['fragment'])
        row[3][1][2] = [0]
        with self.assertRaisesRegex(ValueError, 'unexplained'):
            m.evaluate(row)

    def test_gate(self):
        from collections import defaultdict
        p, c = defaultdict(Counter), defaultdict(Counter)
        for s, mode, o in m.cases():
            p[mode]['MM' if mode.startswith('null') else 'EE'] += 1
        p['cw'] = Counter(EE=6, WE=1, ME=1)
        self.assertIn('stop', m.decision(p, c))
        c['cw']['matched_repair'] = 1
        self.assertEqual(m.decision(p, c), 'matched repair')
        for mode, key in [('dual', 'activated'), ('sweep', 'activated'), ('all', 'marker'),
                          ('all', 'lost_acq'), ('all', 'fragment'), ('all', 'wrong_change')]:
            c[mode][key] = 1
            self.assertIn('reject', m.decision(p, c))
            c[mode][key] = 0
        for pair in ('EW', 'EM', 'MW'):
            p['all'][pair] = 1
            self.assertIn('reject', m.decision(p, c))
            p['all'][pair] = 0
        p['nullcw'] = Counter(MM=1, MW=1)
        self.assertIn('noise', m.decision(p, c))
