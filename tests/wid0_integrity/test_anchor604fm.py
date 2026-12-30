# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from anchor604fm import evaluate, outcome, arguments, KNOWN, FRESH, NULL


class Screen(TestCase):
    exact = [1,1,1,16,1,'cafe']
    wrong = [1,1,1,16,1,'babe']
    miss = [1,1,0,-1,1,'ca']

    def test_positive_and_early(self):
        self.assertEqual(evaluate('cafe',self.wrong,self.exact),(1,[]))
        self.assertEqual(outcome('cafe',[1,1,1,8,1,'ca']),'W')
        self.assertEqual(evaluate('cafe',self.miss,self.wrong),(0,['new wrong']))

    def test_paired_loss(self):
        self.assertEqual(evaluate('cafe',self.exact,self.wrong),(0,['loss','new wrong']))
        self.assertEqual(evaluate('cafe',self.exact,self.miss),(0,['loss']))

    def test_changed(self):
        for row,label in [(self.wrong,'changed wrong'),(self.miss,'changed fragment')]:
            self.assertEqual(evaluate('cafe',row,row),(0,[]))
            self.assertEqual(evaluate('cafe',row,row[:-1]+['ba']),(0,[label]))

    def test_null(self):
        self.assertEqual(evaluate('cafe',self.miss,self.miss,True),(0,[]))
        self.assertEqual(evaluate('cafe',self.miss,self.exact,True),(0,['false completion']))

    def test_generator_order(self):
        panel=KNOWN+FRESH+NULL
        self.assertEqual(len({t[0] for _,t in panel}),13)
        for order,t in panel:
            args=arguments((t,order))
            self.assertEqual((len(args),args[0],args[-2:]),(12,str(t[0]),['both',str(order)]))
