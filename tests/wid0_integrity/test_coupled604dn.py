# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from coupled604dn import trace


class TestCoupled(unittest.TestCase):
    def test_carry(self):
        lines = ['VetoDL 1 2 -5 -0x1p-5', 'PriorDN 0 0 1',
                 'VetoDL 3 7 8 -0x1p-3', 'PriorDN -5 0x1p-2 0']
        self.assertEqual([r[-1] for r in trace(lines)], [1, 0])
        with self.assertRaises(AssertionError):
            trace(lines[2:])
        with self.assertRaises(ValueError):
            trace(lines[:-1])

    def test_hold(self):
        with self.assertRaises(AssertionError):
            trace(['VetoDL 0 1 2 0', 'PriorDN 0 0 1'])
        self.assertEqual(trace([]), [])
