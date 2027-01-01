# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from array import array
import cw53


class Placement(unittest.TestCase):
    def test_schedule(self):
        self.assertEqual(len(set(map(cw53.args,cw53.MODES))),13)
        self.assertEqual(cw53.args('2-third'),('third','10'))
        self.assertEqual(cw53.args('3-combined'),('combined','01'))
        self.assertTrue(set(cw53.FRESH).isdisjoint({26140904,26141004,26141104}))

    def test_attribution(self):
        rows = {'dual':'EE','2-dip':'EE','2-third':'EE','3-combined':'WM','2-combined':'WW'}
        truth = bytes(15)
        e = cw53.bit_errors(bytes(5)+b'\x03'+bytes(9),truth)
        self.assertEqual(e,[0,2,0])
        self.assertTrue(cw53.isolated(rows,e))
        for key in rows:
            self.assertFalse(cw53.isolated({**rows,key:'MM'},e))
        for errors in ([],[0,0,0],[0,1,1],[1,0,0]):
            self.assertFalse(cw53.isolated(rows,errors))

    def test_translation_and_guards(self):
        z = array('d',[0.])*31232
        w = {'null':z,'3-nullcw':z[:],'2-nullcw':z[:]}
        w['3-nullcw'][19170] = w['2-nullcw'][14050] = 1.
        cw53.samples(w,'2-nullcw')
        for i in (1,14050,19200):
            w['2-nullcw'][i] += .25
            with self.assertRaises(ValueError):
                cw53.samples(w,'2-nullcw')
            w['2-nullcw'][i] -= .25

    def test_dip_with_noise(self):
        a = array('d',[2.])*31232
        w = {'null':array('d',[1.])*31232,'dual':a,'2-dip':a[:]}
        for i in range(5120):
            w['2-dip'][13952+i] += (10**(-.4)-1)*min(1.,i/96.,(5119-i)/96.)
        cw53.samples(w,'2-dip')
        w['2-dip'][14700] += .01
        with self.assertRaises(ValueError):
            cw53.samples(w,'2-dip')

    def test_control_extents(self):
        for label,k in [('other',23232),('clean',31232),('cut',24192)]:
            cw53.samples({label:array('d',[0.])*k},label)
            with self.assertRaises(ValueError):
                cw53.samples({label:array('d',[0.])*(k+1)},label)

    def test_old_receipt_scope(self):
        n,m = 26141204,'other'
        h = cw53.EARLY[n,m]
        before = 'binary rest '+cw53.FIRST_DRIVER
        key = 'binary rest current'
        self.assertEqual(cw53.receipt_key(before,key,n,m,h),before)
        for old,seed,mode,digest in [(before,n+100,m,h),(before,n,'cut',h),
                                     (before,n,m,h+'0'),('x'+before,n,m,h)]:
            with self.assertRaises(ValueError):
                cw53.receipt_key(old,key,seed,mode,digest)
