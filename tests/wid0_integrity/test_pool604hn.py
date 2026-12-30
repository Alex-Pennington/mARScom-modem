# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from pool604hn import plan,aggregate,Fraction


class TestPool(TestCase):
    def test_edge(self):
        self.assertEqual(plan([0,1,2,3]),([1,2,3,0,1,2,2,3,0],True))
        with self.assertRaises(ValueError):
            plan([1,2,2,3])

    def test_repeats(self):
        a,edge=plan(list(range(9)))
        self.assertFalse(edge)
        self.assertEqual(len(set(a)),7)
        self.assertEqual(len(set(plan(list(range(12)))[0])),9)

    def test_known(self):
        got=aggregate({0:16,1:20},{0:(1,1),1:(1,0)},[0,1,0])
        self.assertEqual(got,(52,3,2,Fraction(50,117)))
        with self.assertRaises(ValueError):
            aggregate({0:40},{0:(1,0)},[0])
