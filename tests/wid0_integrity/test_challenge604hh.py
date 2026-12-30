# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from challenge604hh import firsts,search,edits


class TestChallenge(TestCase):
    def test_deduplication(self):
        opts=[('a','0','0'),('b','x','y'),('c','x','x'),('d','x','x'),('e','y','y')]
        self.assertEqual(list(firsts(opts,{'0'})),[(2,'c','x'),(4,'e','y')])

    def test_first_joint_witness(self):
        t='0000000000'
        a,b=edits(t)[:2]
        def trial(x,y):
            self.assertNotEqual(x,'third')
            if y==t:
                return (2,2)
            if y==a:
                return (1,1e-10)
            if y==b and x=='second':
                return (2,1)
            return (-2,1)
        rows=[(i,t,x) for i,x in enumerate(['first','second','third'])]
        self.assertIsNone(search(rows[:1],trial))
        self.assertEqual(search(rows,trial),(2,1,'second',(2,2),(2,39,1,1),1,(2,1),1))
