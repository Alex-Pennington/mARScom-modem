# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from short604dk import select


class TestShort(unittest.TestCase):
    def test_cells(self):
        rows = [[[i, -3, 0, 0, lag]] for i, lag in enumerate(
            (0.5, 2, 2, 0.5, 1, 2, 0.5, 0.5))]
        self.assertEqual(select([(1, -3, 'EEE', rows)]), [(1, rows[5])])
        choice = select([(1, -3, 'WWW', rows)])
        self.assertEqual(choice, select([(1, -3, 'WWW', rows[:6]+rows[6:][::-1])]))
        self.assertIn(choice, ([(1, rows[6])], [(1, rows[7])]))
        self.assertFalse(select([(1, -3, 'WWW', rows[:6])]))

    def test_exclusions(self):
        for seed in (1, 32126442):
            with self.assertRaises(AssertionError):
                select([(2, -5, 'WWW', [[[i, -5, 0, 0, .5]]
                                        for i in (0, 1, 2, 3, seed)])])
