# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from spread604cv import spread


class TestSpread(unittest.TestCase):
    def test_leader_and_tie(self):
        self.assertEqual(spread([1, 1, 3, 0, 6], 4), [1, 6, 3, 0])

    def test_nearest_selected(self):
        self.assertEqual(spread([0, 15, 14, 3], 3), [0, 15, 3])

    def test_duplicates(self):
        with self.assertRaises(ValueError):
            spread([0, 0, 1], 3)
