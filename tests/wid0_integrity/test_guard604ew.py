# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from guard604ew import check


class Guard(unittest.TestCase):
    def test_endpoint(self):
        t = 'ab'*48
        a = [1, 1, 0, -1, 11, t]
        b = [1, 1, 1, 384, 11, t]
        self.assertTrue(check(1, t, [a, b]))
        for k, value in enumerate([0, 0, 0, 383, 11, '00'*48]):
            if k != 4:
                c = b.copy()
                c[k] = value
                self.assertFalse(check(1, t, [a, c]))

    def test_unchanged(self):
        a = [1, 1, 1, 24, 2, 'ffff07']
        self.assertTrue(check(0, '000000', [a, a]))
        self.assertFalse(check(0, '000000', [a, a[:5]+['07ffff']]))
        self.assertFalse(check(9, '000000', [a, a]))
        b = [1, 1, 0, -1, 1, 'ab'*5]
        self.assertTrue(check(3, 'ab'*48, [b, b]))
        self.assertFalse(check(3, 'ac'*48, [b, b]))
