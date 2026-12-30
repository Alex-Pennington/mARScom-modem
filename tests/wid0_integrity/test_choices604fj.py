# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from choices604fj import switches
from rates604fj import classify


class Subsets(TestCase):
    def test_only_energy_changes(self):
        x=[({1},set()) for i in range(40)]
        y=[(set(),set()) for i in range(40)]
        y[0][1].update([-3,-1,1])
        y[22][1].add(-1)
        changes,raw=switches(x,y)
        self.assertEqual(changes,[(0,-3,'add'),(0,-1,'add'),(0,1,'add'),(22,-1,'add')])
        self.assertEqual([(i,v) for i,v in enumerate(raw) if v],
                         [(19,1),(21,2),(23,4),(45*15+6,8)])
        rev,back=switches(y,x)
        self.assertEqual(back,raw)
        self.assertEqual([z[2] for z in rev],['drop']*4)

    def test_large_control_group(self):
        x=[(set(),set()) for i in range(40)]
        y=x.copy()
        y[39]=(set(),{1,2,3,4,5,6})
        changes,raw=switches(x,y)
        self.assertEqual(len(changes),1)
        self.assertEqual(raw[-7:],bytes([1]*6+[0]))

    def test_partial_and_wrong_endpoints(self):
        ref='00'*6
        self.assertEqual(classify(ref,[1,1,0,-1,1,ref[:10]]),('M',None))
        self.assertEqual(classify(ref,[1,1,1,40,1,ref[:10]]),('W',None))
        self.assertEqual(classify(ref,[1,1,1,48,2,ref]),('E',[]))
        self.assertEqual(classify(ref,[1,1,1,48,2,ref[:10]+'ff']),('W',[(1,8)]))
