# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from width604ig import split, counts


class Width(unittest.TestCase):
    def test_order_and_prefix(self):
        paths = [(i+1, ((i//24)<<34) | (i%24)) for i in range(1536)]
        wide = [(i+1, ((i//48)<<34) | (i%48)) + ((0, 0, 1) if i%48 >= 24 else ())
                for i in range(3072)]
        extras = split(paths, wide)
        self.assertEqual(len(extras), 1536)
        self.assertEqual(counts(extras, 0), [(1536, 64), (1536, 64), (0, 0), (1536, 64)])
        with self.assertRaises(ValueError):
            split(paths, wide[:-1])
        with self.assertRaises(ValueError):
            split([paths[1]] + paths[1:], wide)

    def test_same_path(self):
        self.assertEqual(counts([(0, 1, 0, 1), (1, 0, 1, 1)], 1),
                         [(1, 1), (1, 1), (2, 1), (0, 0)])
