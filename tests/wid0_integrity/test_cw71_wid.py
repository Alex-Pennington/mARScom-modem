# SPDX-License-Identifier: GPL-3.0-or-later
from array import array
import unittest

import cw71_wid as c


class WidWindow(unittest.TestCase):
    def test_route_count_and_time(self):
        plain = (123, [(1, 0, (75,), 57)])
        self.assertEqual(c.compare(plain, plain), 'unchanged')
        self.assertEqual(c.compare(plain, (124, plain[1])), 'lock')
        self.assertEqual(c.compare(plain, (123, [(1, 0, (75,), 41)])), 'wid')
        for seq in ([], [(1, 1, (75,), 41)], [(1, 0, (48,), 41)]):
            self.assertEqual(c.compare(plain, (123, seq)), 'route or count')

    def test_exact_replacement(self):
        for noise, sign in [(True, -1), (True, 1), (False, 1)]:
            y = array('d', (.1 if noise else .1+c.sweep(i-2112) for i in range(4444)))
            x = array('d', (.1+sign*c.sweep(i-2624) for i in range(4444)))
            c.check_delta(x, y, 2624, sign, noise)
            for index in (2312, 3000, 4300):
                z = x[:]
                z[index] += .001
                with self.assertRaises(ValueError):
                    c.check_delta(z, y, 2624, sign, noise)
