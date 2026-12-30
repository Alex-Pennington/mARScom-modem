# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from missing604fz import rivals,grade


class Missing(TestCase):
    def test_isolate_truth(self):
        t='0000000000'
        a='8000000000'
        b='0000000001'
        opts=[(a,t,a),(t,a,b)]
        pools=rivals(t,opts)
        self.assertEqual(pools['union'],{a,b})
        self.assertEqual(pools['training'],{a})
        self.assertEqual(len(pools['neighbours']),40)
        self.assertTrue(all(int(w,16).bit_count()==1 for w in pools['neighbours']))
        self.assertEqual(opts,[(a,t,a),(t,a,b)])

    def test_ties_and_empty(self):
        scores={'0000000000':2,'0000000001':2,'fffffffffe':3}
        t='0000000000'
        self.assertEqual(grade(t,set(scores)-{t},scores),(1,1,-1,39))
        self.assertEqual(grade(t,set(),scores),(0,0,None,None))
        with self.assertRaises(ValueError):
            grade(t,{t},scores)

    def test_margin(self):
        t='0000000000'
        self.assertEqual(grade(t,{'0000000001'},{t:4,'0000000001':1}),(0,0,3,1))
