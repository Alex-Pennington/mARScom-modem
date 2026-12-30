# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from front604fu import frontier, outcome


class Coverage(TestCase):
    def test_ties_and_dominance(self):
        counts=dict(a=5,b=5,c=4,d=2,e=1,f=1)
        scores=dict(a=2,b=2,c=2,d=3,e=4,f=1)
        kept=frontier(counts,scores)
        self.assertEqual(kept,set('abde'))
        self.assertEqual(outcome('c',counts,kept),('dominated','ambiguous'))
        self.assertEqual(outcome('a',counts,kept),('kept','ambiguous'))
        self.assertEqual(outcome('g',counts,kept),('absent','ambiguous'))

    def test_singletons_and_empty(self):
        front=frontier(dict(a=2,b=2),dict(a=3,b=4))
        self.assertEqual(outcome('b','ab',front),('kept','exact singleton'))
        self.assertEqual(outcome('c','ab',front),('absent','wrong singleton'))
        self.assertEqual(outcome('a','ab',front),('dominated','wrong singleton'))
        self.assertEqual(outcome('a',{},frontier({},{})),('absent','empty'))

    def test_incomplete_inputs(self):
        for c,s in [({'a':1},{}),({'a':1},{'a':float('nan')}),({'a':0},{'a':1})]:
            with self.assertRaises(ValueError):
                frontier(c,s)
