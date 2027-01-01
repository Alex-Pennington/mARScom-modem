# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from cw17 import longest


class CW17(unittest.TestCase):
    def test_time_and_frequency(self):
        a = [f'256 {128*i} 3 1' for i in range(15)]
        b = [f'512 {256*i} {5+i//2} 1' for i in range(8)]
        counts = [(15, 15, 1), (8, 8, 1)]
        self.assertEqual(longest(a+b, counts), 8)
        b[4] = '512 1024 9 1'
        self.assertEqual(longest(a+b, counts), 4)
        b[4] = '512 1024 4 1'
        self.assertEqual(longest(a+b, counts), 4)
        b[4] = '512 1024 7 0'
        self.assertEqual(longest(a+b, [(15, 15, 1), (7, 8, 1)]), 4)
        with self.assertRaisesRegex(ValueError, 'window count'):
            longest(a+b, counts)
        with self.assertRaisesRegex(ValueError, 'trace'):
            longest(a+b[1:], counts)
