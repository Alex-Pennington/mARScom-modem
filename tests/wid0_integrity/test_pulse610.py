# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter, defaultdict
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

import pulse610 as m


class TestPulse(unittest.TestCase):
    def test_design(self):
        rows=list(m.cases())
        self.assertEqual({r[0] for r in rows},set(range(26123900,26123912)))
        self.assertEqual(Counter(r[1] for r in rows),dict(pulse=8,dual=8,clean=2,null=2))
        for i in range(8):
            a,b=rows[2*i:2*i+2]
            self.assertEqual(a[0],b[0])
            self.assertNotEqual(a[2],b[2])
        self.assertEqual(Counter(r[1] for r in rows if r[2]=='01'),
                         Counter(r[1] for r in rows if r[2]=='10'))

    def test_native_mask(self):
        code = """#include <algorithm>
#include <cmath>
#include <vector>
#include <cassert>
""" + m.BLANK + """
int main(){
    std::vector<double> x(100,1),y;
    x[20]=12; y=x;
    assert(blank610(x,y)==0 && x==y);
    x[20]=-13; x[22]=13; y=x;
    assert(blank610(x,y)==27);
    for(int i=0;i<100;++i) assert(y[i]==(i>=16 && i<=42?0:1));
    x.assign(101,1); x[0]=13; x[100]=-13; y=x;
    assert(blank610(x,y)==26 && y[21]==1 && y[95]==1);
    x.assign(100,0); y=x;
    assert(blank610(x,y)==0 && x==y);
}
"""
        with TemporaryDirectory() as tmp:
            exe = Path(tmp)/'check'
            subprocess.run(['g++','-std=c++17','-x','c++','-','-o',exe],
                           input=code,text=True,check=True,timeout=30)
            subprocess.run([exe],check=True,timeout=5)

    def test_paired(self):
        truth='00'*15
        a=[1,1,1,120,4,0,0,0,10,10,0,0,20]
        r=[next(m.cases()),'ab'*32,truth,[[a,'01'+truth[2:],[0]],[a.copy(),truth,[1]]]]
        self.assertEqual(m.evaluate(r)[0],'WE')
        r[-1][1][2]=[0]
        with self.assertRaisesRegex(ValueError,'unexplained'):
            m.evaluate(r)
        r[-1][1][2]=[1]
        r[-1][0][0]=[1,1,0,-1]+a[4:]
        self.assertEqual(m.evaluate(r)[1]['fragment'],1)

    def test_gate(self):
        p=defaultdict(Counter,pulse=Counter(EE=8),dual=Counter(EE=8),
                      clean=Counter(EE=2),null=Counter(MM=2))
        c=defaultdict(Counter)
        self.assertIn('stop',m.decision(p,c))
        p['pulse']=Counter(EE=7,WE=1)
        self.assertEqual(m.decision(p,c),'preliminary pass')
        for key,field in [('dual','activated'),('clean','activated'),('all','marker'),
                          ('all','fragment'),('all','wrong_change')]:
            c[key][field]=1
            self.assertIn('reject',m.decision(p,c))
            c[key][field]=0
        p['all']['EW']=1
        self.assertIn('reject',m.decision(p,c))
