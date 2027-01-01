# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import cw35 as c


class Admission(unittest.TestCase):
    def test_disjoint(self):
        a, b = (list(c.roster(i)) for i in range(2))
        self.assertEqual(len({r[:3] for r in a+b}), 56)
        for g in (a, b):
            self.assertEqual(sum(x[3] for x in g), 14)

    def test_parity(self):
        self.assertEqual(sum(c.parity(b) for b in range(256)), 32)
        for v in (0, 33, 255):
            self.assertTrue(c.parity(v))
            for bit in range(8):
                self.assertFalse(c.parity(v ^ (1 << bit)))

    def test_reads(self):
        for token in ['1/0/83/1/1/1/33', '1/0/17/1/1/1/255', '9/0/17/1/0/1/255',
                      '1/0/17/1/0/1/0', '9/2/-1/0/0/-1', '1/0/-1/0/0/0/1']:
            c.verify_read(token, 1)
        for token in ['9/0/17/1/1/1/255', '1/0/17/1/1/1/0',
                      '1/0/17/0/0/1/33', '1/0/17/1/0/1/33']:
            with self.assertRaises(ValueError):
                c.verify_read(token, 1)

    def test_challenge(self):
        a = c.decode('0 single-fixed 1 17 0 1 1 31 9000 1 0 0 -1 22 3200 - 1/0/17/1/0/1/255', '')
        b = c.decode('1 single-fixed 0 0 -1 0 1 31 0 0 0 0 -1 22 3200 - 1/0/17/1/1/1/255', '')
        self.assertEqual(c.assess(a, b, 0, 3, 7000), 1)
        for bad in [dict(b, valid=1), dict(b, attempt=1), dict(b, trace=a['trace'])]:
            with self.assertRaises(ValueError):
                c.assess(a, bad, 0, 3, 7000)
        with self.assertRaises(ValueError):
            c.assess(a, b, 0, 4, 7000)

    def test_wrong_and_noise(self):
        line = '0 single-fixed 1 17 0 1 1 0 4000 1 1 1 120 22 3200 '
        with self.assertRaises(ValueError):
            c.decode(line + '00 1/0/17/1/0/1/0', '11'*15)
        a = c.decode(line + '11'*15 + ' 1/0/17/1/0/1/0', '11'*15)
        for k in (2, 5, 6):
            with self.assertRaises(ValueError):
                c.assess(a, dict(a, arm=1), 0, k, 6000)
