# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from scope1102a import cc,rc,np,BB,assess


class Support(TestCase):
    def test_separation(self):
        for n,k,expected,p in [(36,2,'not real',2.16318243e-8),
                               (288,2,'real',1.52904770e-6),
                               (288,3,'not real',8.91692762e-10)]:
            correct = np.full(n,20)
            miss = np.zeros(n,int)
            miss[0] = k
            _,s = rc.window_check(correct,correct-miss,np.zeros(n,int),miss,20,20)
            self.assertAlmostEqual(s['p']/p,1.0,places=7)
            self.assertEqual(s['verdict'],expected)
            self.assertTrue(rc.one_byte_power(s,np.full(n-rc.TAIL,100.),'600')[0])

    def test_first_abstention_limits_prefix(self):
        for j in range(5):
            _,_,n,v,bad = assess(0,[],j,True)
            self.assertEqual((n,v,bad),(j*BB,cc.UNVERIFIED,False))

    def test_only_immediate_successor_hides_remainder(self):
        # Independent synthetic symbol placement. Keep the 2+8 split.
        bit = 16*BB-1
        positions = [11520,11560]+[23040+40*i for i in range(8)]
        for j in [None,0,1,2,3,4]:
            _,_,n,v,bad = assess(bit,positions,j,False)
            if j==2:
                self.assertEqual((n,v,bad),(2*BB,cc.UNVERIFIED,True))
            else:
                self.assertEqual((n,v,bad),(0,cc.CONTENT_WRONG,False))
