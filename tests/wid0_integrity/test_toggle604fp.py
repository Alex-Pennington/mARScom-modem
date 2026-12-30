# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from toggle604fp import counts


class Domain(TestCase):
    def setUp(self):
        self.good='0'*10
        self.bad='0'*9+'3'
        self.rows=[(i,o,int(o>0),self.good) for i in range(40) for o in range(-7,8) if o]

    def test_separate_changes_and_errors(self):
        self.rows[0]=(0,-7,0,self.bad)
        self.assertEqual(counts(self.good,self.bad,self.rows),([{0:279,2:1},{0:280}],559))

    def test_exhaustive(self):
        for bad in [self.rows[:-1],self.rows[1:]+self.rows[1:2],
                    self.rows[1:]+[(0,0,1,self.good)],
                    self.rows[1:]+[(0,-7,2,self.bad)]]:
            with self.assertRaises(AssertionError):
                counts(self.good,self.good,bad)
