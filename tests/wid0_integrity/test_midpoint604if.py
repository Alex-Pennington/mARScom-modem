# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from midpoint604if import coverage


class Midpoint(unittest.TestCase):
    def test_support(self):
        rows = [(j+1, (j//24 << 34) | j%24, 1, 2) for j in range(1536)]
        halves = [(j+1, int(j not in [0, 1, 24])) for j in range(1536)]
        self.assertEqual(coverage(rows, halves, 0), (3, 2, 0, 0, 3, 0))
        self.assertEqual(coverage(rows, halves, 1), (1533, 64, 1533, 0, 0, 0))
        self.assertEqual(coverage(rows, halves, 2), (0, 0, 0, 0, 0, 1))
        with self.assertRaises(ValueError):
            coverage(rows, halves[::-1], 0)
