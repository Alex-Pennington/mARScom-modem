# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from split604cx import split, inspect


class TestSplit(unittest.TestCase):
    def test_skip_in_both_directions(self):
        self.assertEqual(split([3, 2, 1], [3, 2, 1, 4], 4), [3, 2, 1, 4])

    def test_exhausted(self):
        with self.assertRaises(ValueError):
            split([1], [1], 2)

    def test_new_only_beyond_budget(self):
        original = list(range(1, 101))
        left = original[:32]+[0]+original[32:]
        right = original[::-1]
        self.assertEqual(inspect(original, left, right, 0),
                         (33, None, None, False, False, False))
