# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from training604he import compare,path,edits,np,h


class TestTraining(TestCase):
    def test_cyclic_orientation(self):
        for w in ('0000000000','83a437912f','ffffffffff'):
            labels=h.labels(w)
            bits=np.stack((labels//2,labels%2),axis=1).astype(float)
            soft=1-2*bits.ravel()
            win,delta=path(w,soft)
            self.assertEqual(win,w)
            self.assertGreater(delta,0)
            self.assertLess(path(edits(w)[0],soft)[1],0)
            self.assertEqual(path(w,np.zeros(80))[1],0)

    def test_forced_ranks(self):
        self.assertEqual(compare('1',{'1':-2}),(1,None,0))
        self.assertEqual(compare('1',{'1':-2,'2':-1}),(2,-1,2))
        self.assertEqual(compare('1',{'1':-2,'2':-2+1e-9}),(1,0,None))
        with self.assertRaises(ValueError):
            compare('1',{'2':3})

    def test_tied_rivals(self):
        self.assertEqual(compare('1',{'1':1,'2':2,'3':2}),(3,-1,None))
