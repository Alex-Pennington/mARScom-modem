# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import fractional607 as p
from test_flank607 import row


class TestProfile(unittest.TestCase):
    zero = '00'*15
    bad = '00'*5+'ff'+'00'*9

    def test_fresh(self):
        new = list(p.cases())
        self.assertEqual(len(new), 40)
        self.assertEqual({x[0] for x in new}, set(range(26123400, 26123416)))
        self.assertEqual([[i-100, m, o] for i, m, o in new], list(p.fixed.cases()))

    def test_single(self):
        a = row(self.bad, self.zero)
        b = row(self.bad, self.bad, 0, 0)
        for r in (a, b):
            r[0][1] = 'singleDip'
        self.assertTrue(p.compare(a, b))
        self.assertFalse(p.compare(a, a))

    def test_held_exposure(self):
        a = row(self.zero, self.zero)
        self.assertTrue(p.compare(a, a))
        self.assertFalse(p.compare(a, row(self.zero, self.zero, 0, 0)))
        self.assertFalse(p.compare(a, row(self.zero, self.bad)))

    def test_wrong(self):
        a = row(self.bad, self.bad, -5, 4)
        self.assertTrue(p.compare(a, a))
        self.assertTrue(p.compare(a, row(self.bad, self.zero)))
        self.assertFalse(p.compare(a, row(self.bad, self.bad.replace('ff', 'fe'))))

    def test_reject_drift(self):
        a = row(self.bad, self.bad)
        b = row(self.bad, self.bad)
        b[1] = '1'*64
        with self.assertRaisesRegex(ValueError, 'stock mismatch'):
            p.compare(a, b)
        with self.assertRaisesRegex(ValueError, 'stock mismatch'):
            p.compare(a, row(self.zero, self.zero))


if __name__ == '__main__':
    unittest.main()
