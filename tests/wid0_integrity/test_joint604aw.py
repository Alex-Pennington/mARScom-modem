# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from joint604aw import fresh,SELECTED,grade


class FixedScreen(TestCase):
    def test_disjoint(self):
        cases = list(fresh())
        self.assertEqual([t[0] for _,t,_,_ in cases],
                         [30128300+n for n in (15,22,24,38,54,58,61,62,69,82,87,90)])
        self.assertEqual([o for o,_,_,_ in cases],[1,2]*6)
        self.assertTrue(all(len(h)>=70 and len(h)%10==0 and t[0] not in SELECTED
                            for _,t,h,_ in cases))
        self.assertEqual([t[-2] for _,t,_,_ in cases],['dual']*10+['null']*2)
        self.assertEqual([t[1] for _,t,_,_ in cases],[-3,-5,-5,-3]*2+[8,8,-5,-3])

    def test_do_not_credit_partial_repair(self):
        a = [1,1,1,8,'ff']
        b = [1,1,1,8,'01']
        self.assertEqual(grade('weak','00',a,b),('WW',False))
        self.assertEqual(grade('weak','00',a,a),('WW',True))
