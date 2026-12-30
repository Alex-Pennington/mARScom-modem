# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from veto604hq import check


class TestVeto(TestCase):
    def test_conjunction(self):
        a={'a':3,'b':2}
        b={'a':1,'b':5}
        c={'b':0,'a':4}
        self.assertEqual(check([(a,c),(c,a)]),('a','a','a',1))
        self.assertEqual(check([(a,a),(b,b)]),('a','b',None,4))
        self.assertEqual(check([(a,a),(a,b)]),('a',None,None,None))

    def test_no_margin(self):
        x={'a':2}
        self.assertEqual(check([(x,x),(x,x)]),('a','a','a',None))
        self.assertEqual(check([({},{}),({},{})]),(None,None,None,None))
