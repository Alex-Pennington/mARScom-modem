# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from distance604ie import compare


class Distance(unittest.TestCase):
    def test_singleton_and_radius(self):
        paths = [(j+1, (j//24 << 34) | j%24, 0, 0) for j in range(1536)]
        paths[0] = (1, 0, 0, 7)
        self.assertEqual(compare(paths, 7), ((3, 1, 2, 2, 1), (1, 0), 1))
        self.assertEqual(compare(paths, 0)[0], (0, 1, 1, 1, 64))
        self.assertEqual(compare(paths, 1), (None, (1, 0), 0))
        with self.assertRaises(ValueError):
            compare(paths[:-1], 0)

    def test_inclusive_radius(self):
        rows = [(j+1, (j//24 << 34) | j%24, 3, 0) for j in range(1536)]
        self.assertEqual(compare(rows, 3), ((2, 1, 1, 2, 64), (2, 64), 64))
