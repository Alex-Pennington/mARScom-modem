# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from transfer604gp import np,additions,metrics,h,TRIPLES,classify
from train516 import rake


class Transfer(TestCase):
    def test_additive(self):
        center=np.zeros((40,15))
        center[:,7]=1
        full=additions(center)
        self.assertEqual(len(full),9)
        self.assertEqual([int((row-center).sum()) for row in full],
                         [20,20,19,20,22,23,19,17,22])
        for triple,mask in zip(TRIPLES,full):
            self.assertEqual(tuple(np.flatnonzero((mask!=center).any(axis=1))),triple)
        extra=center.copy()
        extra[::2,::3]=1
        np.testing.assert_array_equal(additions(extra),np.maximum(extra,full))

    def test_direct(self):
        rng=np.random.default_rng(604)
        z=rng.normal(size=(40,15,4))+1j*rng.normal(size=(40,15,4))
        m=additions(rng.integers(0,2,(40,15)))
        labels=h.labels('4562abcdef')
        for actual,row in zip(metrics(z,labels,m),m):
            np.testing.assert_allclose(actual.ravel(),rake(z,row,labels),atol=1e-10,rtol=0)

    def test_pairs(self):
        self.assertEqual([classify(0,a,b) for a,b in [(0,0),(0,1),(1,0),(1,1),(1,2)]],
                         ['kept','loss','gain','same wrong','changed wrong'])
