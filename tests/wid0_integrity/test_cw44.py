# SPDX-License-Identifier: GPL-3.0-or-later
import math
import unittest

import cw44 as c


class Header(unittest.TestCase):
    def test_disjoint(self):
        fresh = list(c.roster())
        self.assertEqual(len({q[:3] for q in fresh}), 20)
        self.assertEqual(sum(q[3] for q in fresh), 10)
        self.assertEqual(set(c.SEEDS), {26138004, 26138104})

    def test_selected(self):
        a = '0 single-fixed 1 926 14 1 1 0 32234.7956067639 0 0 0 -1 10 3200 - 1/0/926/1/0/1/0.2/0'
        b = '1 single-fixed 0 0 -1 0 0 -1 -1 0 0 0 -1 11 3200 - 1/0/926/1/1/1/0.2/0'
        self.assertEqual(c.selected(a, b), [0.2])
        for x, y in [(a.replace('32234', '33234'), b), (a, b.replace('0.2/', '0.35/')),
                     (a, b.replace('0.2/', '0.1/')), (a, '1'+a[1:])]:
            with self.assertRaises(ValueError):
                c.selected(x, y)

    def test_support(self):
        w = {1: [1.]*25000, 2: [1.]*4444, 5: [0.]*31232, 6: [0.]*31232}
        for i in range(13952, 24192):
            w[6][i] = min(1., (i-13952)/96., (24191-i)/96.)*math.cos(
                2.92 + 2*math.pi*(1638.+120.*i/31231.)*i/9600.)
        c.twins(w)
        for k, i in [(2, 4100), (5, 124), (6, 15515), (5, 26000)]:
            z = w[k][i]
            w[k][i] += 1.e-4
            with self.assertRaises(ValueError):
                c.twins(w)
            w[k][i] = z
