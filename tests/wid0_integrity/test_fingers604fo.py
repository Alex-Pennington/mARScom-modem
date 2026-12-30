# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from fingers604fo import partition


class Partition(TestCase):
    def setUp(self):
        self.xs=list('abcdefgh')
        self.groups={(-1,99):(2,-1,'c','f'), (3,99):(2,-1,'c','f'),
                     (3,-2):(1,0,'a','f'), (3,1):(1,1,'c','h'),
                     (-1,-2):(1,-1,'a','f'), (-1,1):(1,-1,'c','h')}

    def test_symbol_and_two_fingers(self):
        self.assertEqual(partition(2,self.xs,self.groups),{(3,-2),(3,1)})

    def test_no_flips(self):
        self.assertEqual(partition(0,list('aaaaaaaa'),{(-1,99):(0,-1,'a','a')}),set())

    def test_reject_missing_and_wrong_direction(self):
        for key in self.groups:
            bad=self.groups.copy()
            del bad[key]
            with self.assertRaises(AssertionError):
                partition(2,self.xs,bad)
        for key in [(-1,99), (3,99), (-1,1)]:
            bad=self.groups.copy()
            n,s,x,y=bad[key]
            bad[key]=n,s,y,x
            with self.assertRaises(AssertionError):
                partition(2,self.xs,bad)
