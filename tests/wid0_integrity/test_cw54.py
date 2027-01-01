# SPDX-License-Identifier: GPL-3.0-or-later
from array import array
import unittest
from unittest.mock import patch
import cw54


class Sustained(unittest.TestCase):
    def test_scope(self):
        self.assertEqual(len(set(map(cw54.args,cw54.MODES))),11)
        rows = {k:'EE' for k in ('dual','third','2-dip','3-dip','3-combined')}
        rows['2-combined'] = 'WW'
        self.assertTrue(cw54.isolated(rows,[0,1,0],True))
        self.assertFalse(cw54.isolated(rows,[1,1,0],True))
        self.assertFalse(cw54.isolated(rows,[0,1,0],False))
        rows['3-combined'] = 'MM'
        self.assertFalse(cw54.isolated(rows,[0,1,0],True))

    def test_conflict(self):
        line = '0 0 1 6522 1 0 1 7 17 1 1 120 4 3 1 8820 nine-fixed '
        msg = bytes(15)
        bad = bytes(9)+bytes([1])+bytes(5)
        native = line+bad.hex()
        alt = '98 175 0 0 1 0 1 7 17 1 1 120 4 0 0 -1 - '+msg.hex()
        lines = [native,alt,alt]
        for i in range(3):
            lines += [f'{i} .5 1 0 0 0 0',f'{i} .5 1 0 0 {int(i==0)} {int(i==0)}']
        with patch.object(cw54.cw18,'evidence',return_value=(7,8,True,1,[])):
            self.assertEqual(cw54.flag(lines,[]),msg)
            self.assertIsNone(cw54.flag(lines[:-1],[]))
            self.assertIsNone(cw54.flag([native,alt[:-30]+bad.hex()]+lines[2:],[]))
            with self.assertRaises(ValueError):
                cw54.flag([native,native]+lines[2:],[])
            self.assertIsNone(cw54.flag(lines[:-1]+['2 .5 1 0 1 0 0'],[]))
        with patch.object(cw54.cw18,'evidence',return_value=(7,7,True,1,[])):
            self.assertIsNone(cw54.flag(lines,[]))

    def test_dip_support(self):
        z = array('d',[0.])*31232
        a = array('d',[1.])*31232
        pulse = z[:]
        pulse[14550] = pulse[19200] = .1
        w = dict(null=z,dual=a,nullcw=pulse,third=array('d',(v+1 for v in pulse)))
        cw54.samples(w,'nullcw')
        cw54.samples(w,'third')
        w['2-combined'] = w['third'][:]
        for k in range(5120):
            w['2-combined'][k+13952] += (10**(-.4)-1)*min(1.,k/96.,(5119-k)/96.)
        cw54.samples(w,'2-combined')
        w['2-combined'][19200] = 1.
        with self.assertRaises(ValueError):
            cw54.samples(w,'2-combined')
