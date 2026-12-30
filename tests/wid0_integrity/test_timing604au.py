# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from timing604au import choose,parse


class Predictions(TestCase):
    def test_strict_including_word_zero(self):
        self.assertEqual(choose({8:(4,1,1,1),0:(0,2,3,2),7:(3,1,2,0)}),
                         (0,[8,0,0,0]))

    def test_abstain(self):
        for z in (0,1):
            self.assertEqual(choose({8:(0,1,1,1),0:(2,2,2,z)})[0],8)
        self.assertEqual(choose({5:(1,2,3,4)})[0],5)
        with self.assertRaises(AssertionError):
            choose({5:(1,2,float('nan'),4)})

    def test_block_identity_and_repeated_scores(self):
        arm = [None]*5+[1,0,0,'0000000000']
        stage = 'Stage 0 33 0.1 1 5 6 1 1 0'
        row = 'Compare 33 0 0 0 0 0 1 1 2 3 4 1 1 2 3 4'
        self.assertEqual(list(parse([stage,row],0,arm)),[0,1])
        for bad in (row[:-1]+'5',row.replace('33','34'),row+' 0'):
            with self.assertRaises((AssertionError,ValueError)):
                parse([stage,bad],0,arm)
