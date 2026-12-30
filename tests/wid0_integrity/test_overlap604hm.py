# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from overlap604hm import shifted,rate,Fraction,certify,np


class TestOverlap(TestCase):
    def test_rank_is_within_matching_indices(self):
        opts=[(str(i),'w','w' if i%3==0 else 'x') for i in range(24)]
        self.assertEqual(shifted(opts,'w',1),[9,15,21])
        self.assertEqual(shifted(opts,'w',-1),[3,9,15])
        with self.assertRaises(ValueError):
            shifted(opts,'w',3)

    def test_denominator(self):
        self.assertEqual(rate('abcd',[1,0,1,1],{'a'}),Fraction(2,3))
        with self.assertRaises(ValueError):
            rate('aa',[0,0],set())
        with self.assertRaises(ValueError):
            rate('ab',[0,1],{'a','b'})

    def test_bound(self):
        rows=np.array([[-11,1,0],[15,-3,0]]+[[1,-1,2]]*4)
        self.assertEqual(certify(rows),0)
        rows[1,2]=1
        with self.assertRaises(AssertionError):
            certify(rows)
