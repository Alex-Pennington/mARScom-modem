# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from scope603au import category


class Scope(TestCase):
    def test_missing(self):
        truth = '010203040506'
        for ident,blocks,expected in [(0,2,'ineligible'),(1,1,'ineligible'),
                                      (1,2,'possible_last_ok')]:
            self.assertEqual(category(truth,[1,ident,0,-1,blocks,truth+'00000000'],'M'),
                             expected)
        self.assertEqual(category(truth,[1,1,0,-1,2,truth],'M'),'short')

    def test_damage(self):
        truth = '010203040506'
        for data,label in [('000203040506','early'),('010203040507','last'),
                           ('000203040507','both')]:
            self.assertEqual(category(truth,[1,1,1,48,2,data],'W'),label)
        self.assertEqual(category(truth,[1,1,0,-1,2,'00020304050600000000'],'M'),
                         'expose_last_ok')
