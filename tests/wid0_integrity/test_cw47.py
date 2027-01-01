# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import cw47 as c


class LongControls(unittest.TestCase):
    def test_roster(self):
        rows = list(c.roster())
        self.assertEqual(len({x[:3] for x in rows}), 20)
        self.assertEqual(sum(x[-1] for x in rows), 10)
        self.assertEqual({x[0] for x in rows}, {26138804, 26138904})

    def test_prevention(self):
        x = '0 single-fixed 1 50 0 1 1 0 41353.8379771055 1 0 0 -1 9 1024 - 1/0/50/1/0/1/0.24/0'
        y = '1 single-fixed 0 0 -1 0 0 -1 -1 0 0 0 -1 10 1024 - 1/0/50/1/1/1/0.24/0'
        self.assertEqual(c.selected(x, y), [0.24])
        for a, b in ((x, '1'+x[1:]), (x.replace('1055 1', '1055 0'), y),
                     (x, y.replace('0.24', '0.35')), (x, y.replace('0.24', '0.15'))):
            with self.assertRaises(ValueError):
                c.selected(a, b)

    def test_true_long(self):
        truth = 'ab'*15
        a = '0 single-fixed 1 50 0 1 1 0 3912 1 1 1 120 9 1024 '+truth+' 1/0/50/1/0/1/0.96/0'
        b = '1'+a[1:]
        self.assertEqual(c.controls(a, b, truth, 0, 0)[:3], (0, 0, 1))
        for other in (b.replace(' 50 ', ' 17 '), b.replace(' 120 ', ' 112 '),
                      b.replace('ab', 'ba'), b.replace('0.96', '0.34')):
            with self.assertRaises(ValueError):
                c.controls(a, other, truth, 0, 0)
