# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from expand604hf import gain,h,margins,nested,np


class TestExpandedLists(TestCase):
    def test_nested(self):
        opts=[('6','1','1'),('7','2','3'),('7','3','2')]
        groups=list(nested('0',opts,['4','2','4']))
        self.assertEqual(groups,[set(x) for x in ('01','0123','01234','0123467')])

    def test_margin(self):
        g=[set(x) for x in ('0','01','012','0123')]
        scores={'0':1,'1':1-1e-9,'2':2,'3':0}
        rows=list(margins('0',g,scores))
        self.assertEqual(rows,[(0,0,0,None,None,False),(1,0,1,0,1,True),
                               (2,1,1,-1,1,True),(3,1,1,-1,1,False)])
        with self.assertRaises(ValueError):
            list(margins('0',g[::-1],scores))

    def test_energy_difference(self):
        rng=np.random.default_rng(604)
        z=rng.normal(size=(40,15,4))+1j*rng.normal(size=(40,15,4))
        used=rng.integers(0,2,size=z.shape[:2])
        w='abcde00015'
        self.assertAlmostEqual(gain(w,z,used),h.score(w,z,used).sum())
