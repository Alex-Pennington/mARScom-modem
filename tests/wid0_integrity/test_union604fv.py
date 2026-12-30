# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from union604fv import pools, compare


class Union(TestCase):
    def test_union_preserves_two_occurrences(self):
        p=pools([(0,'a','b'),(1,'a','a'),(2,'c','d')])
        self.assertEqual(p['shared'],dict(a=1))
        self.assertEqual(p['union'],dict(a=3,b=1,c=1,d=1))

    def test_dominated_after_inclusion(self):
        c=dict(t=2,r=3,x=10)
        s=dict(t=4.,r=5.,x=1.,z=9.)
        self.assertEqual(compare('t',c,s),({'x','r'},(3,2),1))
        self.assertEqual(compare('z',c,s),({'x','r'},None,0))

    def test_equal_both_is_not_dominated(self):
        c=dict(t=1,x=1)
        self.assertEqual(compare('t',c,c),({'t','x'},(1,1),0))
