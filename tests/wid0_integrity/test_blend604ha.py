# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from blend604ha import bound,problem,verify,np,simplex


class SharedChannel(TestCase):
    def test_opposed_views(self):
        a=np.array([[3.,-1.],[-2.,2.]])
        w,v,lo,hi=bound(a)
        np.testing.assert_allclose(w,[3/8,5/8])
        np.testing.assert_allclose(v,[.5,.5])
        np.testing.assert_allclose([lo,hi],[.5,.5])
        self.assertEqual(bound(a[:,1:])[2],-1.)

    def test_ties_and_infeasibility(self):
        self.assertAlmostEqual(bound(np.array([[1.,-1.],[-1.,1.]]))[2],0.)
        self.assertAlmostEqual(bound(np.array([[-3.,-2.,-1.]]))[3],-1.)
        with self.assertRaises(ValueError):
            simplex([-.1,1.1])

    def test_direct_and_permuted(self):
        rng=np.random.default_rng(604)
        frames=[rng.normal(size=(40,15,4))+1j*rng.normal(size=(40,15,4)) for _ in range(2)]
        mask=rng.integers(0,2,(40,15))
        c={'1234567890':1,'ff00ff00ff':3,'aba101cd02':4,'dddddddddd':5}
        words,m=problem('aba101cd02',c,frames,mask)
        for i in (0,1):
            w,v,lo,hi=bound(m[:,i:])
            verify(np.r_[np.zeros(i),w],words,frames,mask,m)
            self.assertAlmostEqual(bound(m[::-1,i:][:,::-1])[2],lo,places=7)
