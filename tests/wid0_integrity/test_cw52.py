# SPDX-License-Identifier: GPL-3.0-or-later
"""Adverse receipt and independence checks for the offline CW52 observer."""
import unittest

import cw52


class TestCW52(unittest.TestCase):
    def setUp(self):
        self.msg = bytes(range(15))
        self.row = ['prediction 1 1 5696 5696 5696 0 0 8',
                    'track 0 4 .6', 'track 0 0 .55']
        for n in (40,20):
            self.row.append(f'{n} {n} 0 0 1 0 1 7 17 1 1 120 4 0 0 -1 - '+self.msg.hex())
        data = self.msg + cw52.audit.MARKER + bytes(1)
        for arm in (1,2):
            for i in range(0,20,5):
                v = int.from_bytes(data[i:i+5], 'big')
                self.row.append(f'{arm} .8 0 0 {v} {v} {v}')

    def test_extraction(self):
        a,b = cw52.split(['n','stock','decision']+self.row+['prefix 1'])
        self.assertEqual(a,['n','stock','decision','prefix 1'])
        self.assertEqual(b,self.row)
        self.assertTrue(cw52.observe(b,self.msg))
        with self.assertRaises(ValueError):
            cw52.split(['n','stock','decision']+self.row+['prefix 0'])

    def test_training_sets(self):
        # Include the SRRC radius on both sides of every fit sample.
        groups = [{256+288*j+k for j in range(arm,16,2) for k in range(-32,192+32)}
                  for arm in range(2)]
        self.assertTrue(groups[0].isdisjoint(groups[1]))
        self.assertGreaterEqual(min(groups[0]),0)
        self.assertLess(max(groups[1]),5120-32)

    def test_support(self):
        for bad in ['track 0 0 .249','track 0 -12 .5','track 1195.3125 64 .7']:
            self.assertFalse(cw52.consistent([self.row[1],bad]))
        for bad in ['track 0 1 .5','track 0 0 nan','track 12 4 .9']:
            with self.assertRaises(ValueError):
                cw52.consistent([self.row[1],bad])

    def test_wrong_or_incomplete(self):
        for i,j,value in [(0,4,5695),(0,6,1),(0,8,7),(0,2,0),
                          (3,0,19),(4,11,119),(3,17,'00'*15),
                          (5,4,1),(10,6,1),(7,6,1),(12,5,1),(8,0,2)]:
            rows = self.row.copy()
            fields = rows[i].split()
            fields[j] = str(value)
            rows[i] = ' '.join(fields)
            with self.subTest(i=i,j=j), self.assertRaises(ValueError):
                cw52.observe(rows,self.msg)

    def test_unstable_first_pass(self):
        self.row[7] = ' '.join(self.row[7].split()[:4]+['0']+self.row[7].split()[-2:])
        with self.assertRaises(ValueError):
            cw52.observe(self.row,self.msg)
        self.row[0] = self.row[0].replace('1 1 ', '1 0 ')
        self.assertFalse(cw52.observe(self.row,self.msg))
