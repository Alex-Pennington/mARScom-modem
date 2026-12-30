# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from within604hk import leaders,exact_bound,Fraction,np


class TestWithin(TestCase):
    def test_rational(self):
        w,v,gaps,limit=exact_bound([[2,0,0],[0,3,0],[0,0,6]])
        self.assertEqual(limit,1)
        self.assertEqual(list(w),[Fraction(1,2),Fraction(1,3),Fraction(1,6)])
        self.assertTrue(all(x==1 for x in gaps))

    def test_nonpositive(self):
        self.assertEqual(exact_bound([[0,1],[-1,0]])[-1],0)
        self.assertEqual(exact_bound([[-1,-2],[0,0]])[-1],-1)
        with self.assertRaises(ValueError):
            exact_bound([[0.3]])

    def test_keep_all_leaders(self):
        self.assertEqual(leaders({'x':3,'a':3-1e-9,'b':2}),['a','x'])
        with self.assertRaises(ValueError):
            leaders({'x':np.inf})
