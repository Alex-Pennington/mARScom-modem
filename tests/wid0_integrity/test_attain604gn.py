# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from itertools import product
from attain604gn import np,subsets,envelope,contributions,matched,h


class Envelope(TestCase):
    def test_all_supersets(self):
        for used in [[0,1,1,0],[1,1,1,1],[0,0,0,0]]:
            expected={x for x in product([0,1],repeat=4) if all(a>=b for a,b in zip(x,used))}
            actual=subsets(used)
            self.assertEqual(set(map(tuple,actual)),expected)
            self.assertEqual(len(actual),len(expected))
            np.testing.assert_array_equal(actual[0],used)

    def test_direct_maxima(self):
        z=np.random.default_rng(604).normal(size=(6,4))
        for label in range(4):
            original,upper=envelope(z,[1,0,0,1,0,1],label)
            rows=[]
            for i,j,k in product([0,1],repeat=3):
                a,b,c,d=np.array([1,i,j,1,k,1])@z
                x=max(a,b)-max(c,d)
                y=max(a,c)-max(b,d)
                s=np.array([x+y,x-y,y-x,-x-y])
                rows.append(s[label]-s)
            np.testing.assert_allclose(original,rows[0],atol=1e-10)
            np.testing.assert_allclose(upper,np.max(rows,axis=0),atol=1e-10)

    def test_full_finger_sum(self):
        rng=np.random.default_rng(604)
        t=h.labels('abcdef0123')
        z=rng.normal(size=(40,15,4))+1j*rng.normal(size=(40,15,4))
        pieces=contributions(z,t)
        np.testing.assert_allclose(pieces.sum(axis=1),matched(z,np.ones((40,15)),t))
