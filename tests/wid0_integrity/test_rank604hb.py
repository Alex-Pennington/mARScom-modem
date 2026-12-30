# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from rank604hb import winner,rank,np


class BlindRanks(TestCase):
    def test_abstain(self):
        self.assertIsNone(winner({}))
        self.assertIsNone(winner({'x':(0.,0.),'y':(-1.,-1.)}))
        self.assertIsNone(winner({'x':(2.,2.),'y':(2.,2.)}))
        self.assertIsNone(winner({'x':(2.,2.+1e-7),'y':(2.+1e-7,2.+1e-7)}))
        self.assertEqual(winner({'x':(2.,2.),'y':(1.,1.)}),'x')
        with self.assertRaises(ValueError):
            winner({'x':(1.,1.),'y':(1.,np.nan)})

    def test_support_and_order_independent(self):
        c={'0123456789':1,'0234fedcba':5,'fffeee2222':12}
        rng=np.random.default_rng(604)
        z=rng.normal(size=(2,40,15,4))+1j*rng.normal(size=(2,40,15,4))
        used=np.ones((40,15))
        a,first=rank(c,z,used)
        b,second=rank({w:5 for w in reversed(c)},z[::-1],used)
        self.assertEqual(a,b)
        for w in c:
            np.testing.assert_allclose(first[w],second[w],rtol=0,atol=1e-8)

    def test_singleton_and_empty(self):
        self.assertEqual(rank({'x':1},None,None),('x',{}))
        self.assertEqual(rank({},None,None),(None,{}))
