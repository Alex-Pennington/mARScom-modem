# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from frames604fy import np,validate,scores_for,h,KNOWN,FRESH,WRONG


class Frames(TestCase):
    def setUp(self):
        rng=np.random.default_rng(604)
        shape=(40,15,4)
        self.z=rng.normal(size=shape)+1j*rng.normal(size=shape)
        self.used=np.ones(shape[:2])
        self.native=self.z*np.exp(1j*np.arange(40))[:,None,None]

    def test_frame_invariants(self):
        z,m=self.z,self.used
        validate(self.native,z,m,m)
        with self.assertRaises(AssertionError):
            validate(self.native,z,m,1-m)
        with self.assertRaises(AssertionError):
            validate(1.1*self.native,z,m,m)
        self.native[12,4,0]*=-1
        with self.assertRaises(AssertionError):
            validate(self.native,z,m,m)

    def test_direct_residual(self):
        word='1abcd234ef'
        m=self.used
        m[::2,4]=0
        z=self.z[np.arange(40),:,h.labels(word)]
        g=h.weights()@z
        values=dict(scores_for([word],self.z,m))
        self.assertEqual(set(values),{0.5,1})
        for s,row in values.items():
            self.assertAlmostEqual(row[word],float((m*(abs(z)**2-abs(z-s*g)**2)).sum()))

    def test_roster(self):
        ids={args[0] for _,args in KNOWN+FRESH}
        self.assertEqual(len(ids),10)
        self.assertEqual(WRONG & {args[0] for _,args in KNOWN},{4808152,4902794})
        for draw in (1,2):
            for bad in (True,False):
                self.assertEqual(sum(n==draw and (a[0] in WRONG)==bad for n,a in FRESH),2)
