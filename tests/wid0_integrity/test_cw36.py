# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import cw36 as c


class Support(unittest.TestCase):
    def test_roster(self):
        draws = [list(c.roster(i)) for i in range(3)]
        self.assertEqual(draws[0], [c.SELECTED])
        self.assertEqual(len({a[:3] for group in draws for a in group}), 41)
        self.assertEqual([sum(x[3] for x in g) for g in draws], [1, 10, 10])

    def test_boundary(self):
        for token in ['1/0/17/1/1/1/0.34999/0', '1/0/17/1/0/1/0.35/0',
                      '1/0/17/1/1/1/0.99/33', '9/0/17/1/0/1/-1/0',
                      '1/0/-1/0/0/0/-1/4']:
            c.trace(token, 1)
        for token in ['1/0/17/1/0/1/0.28/0', '1/0/17/1/1/1/0.39/0',
                      '1/0/17/1/1/1/nan/0', '1/0/17/0/0/1/-1/0']:
            with self.assertRaises(ValueError):
                c.trace(token, 1)

    def test_gate(self):
        stats = dict(rows=20, removed=1, stock_ns=10, trial_ns=15)
        self.assertTrue(c.advance(stats, 1))
        for change in [dict(rows=19), dict(removed=0), dict(trial_ns=16)]:
            self.assertFalse(c.advance({**stats, **change}, 1))

    def test_prevention(self):
        a = '0 single-fixed 1 205 3 1 1 0 22673 0 0 0 -1 10 3200 - 1/0/-1/0/0/0/-1/4 1/0/205/1/0/1/0.2/0'
        b = '1 single-fixed 0 0 -1 0 0 -1 -1 0 0 0 -1 11 3200 - 1/0/-1/0/0/0/-1/4 1/0/205/1/1/1/0.2/0'
        self.assertEqual(c.assess((a, b), '', 1, 5, True), (1, 0, 0, [0.2]))
        for bad in [b.replace('/0.2/', '/0.22/'), b.replace('0 0 -1 0', '1 205 3 1'),
                    b.replace('3200', '70000')]:
            with self.assertRaises(ValueError):
                c.assess((a, bad), '', 1, 5, True)
