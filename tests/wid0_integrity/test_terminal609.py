# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import terminal609 as t


def event(payload=False, fill=False):
    truth = '00'*120
    old = '00'*73+('01' if payload else '00')+'00'*46
    stock = t.bits(old[144:]+'4b65a5b2'+'00'*20)
    proposal = t.bits(truth[144:]+'4b65a5b2'+'00'*20)
    if fill:
        stock[494] = 1
    vote = int(stock!=proposal)
    edit = int(payload and not fill)
    x = [1,1,1,960,2,0,0,0,100,120,0,0,1000]
    a = [x,old,[1,0,0,0,0]]
    b = [x.copy(),truth if edit else old,[1,vote,vote,vote,edit]+stock*3+proposal]
    return [t.selected()[0],'aa'*32,truth,[a,b]]


class TestTerminal(unittest.TestCase):
    def test_disjoint(self):
        self.assertEqual({x[1] for x in t.selected()},{'--','-+','+-','++'})
        self.assertEqual({x[0] for x in t.selected()},{26123703})
        self.assertEqual(len(list(t.fresh())),12)
        self.assertEqual({x[0] for x in t.fresh()},
                         {26123800,26123801,26123805,26123806,26123807,26123808})
        self.assertTrue({x[0] for x in t.fresh()}.isdisjoint(x[0] for x in t.base.cases()))

    def test_first_block_and_output(self):
        pair, errors, c = t.evaluate(event(True))
        self.assertEqual((pair, errors, c['edits']),('WE',[1,1,1,0],1))
        r = event(True)
        r[3][1][1] = '01'+'00'*119
        with self.assertRaisesRegex(ValueError,'edit'):
            t.evaluate(r)
        r = event(True)
        r[3][1][2][2] = 0
        with self.assertRaisesRegex(ValueError,'votes'):
            t.evaluate(r)

    def test_fill_not_payload(self):
        pair, errors, c = t.evaluate(event(False,True))
        self.assertEqual((pair, errors, c['edits']), ('EE',[0]*4,0))
        r = event(True,True)
        self.assertEqual(t.evaluate(r)[0],'WW')
        r[3][1][2][4] = 1
        r[3][1][1] = r[2]
        with self.assertRaisesRegex(ValueError,'marker guard'):
            t.evaluate(r)

    def test_first_marker(self):
        r = event(True)
        b = r[3][1]
        b[2][5+1728:5+1728+32] = t.bits('4b65a5b2')
        b[1] = '00'*72+'4b65a5b2'+'00'*44
        with self.assertRaisesRegex(ValueError,'marker guard'):
            t.evaluate(r)
        b[2].pop()
        with self.assertRaisesRegex(ValueError,'trace'):
            t.evaluate(r)
