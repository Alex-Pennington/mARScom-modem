# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from visits604dp import grade


class TestVisits(unittest.TestCase):
    def test_unique_and_tie(self):
        visits = [(1, .1), (2, .1), (1, .1)]
        self.assertEqual(grade(visits, 1, 1, 2), (2, 2, 0))
        self.assertEqual(grade(visits, 3, 1, 2), (2, None, 1))

    def test_inconsistent(self):
        with self.assertRaises(AssertionError):
            grade([(0, .1), (0, .2)], 0, 0, 0)
        with self.assertRaises(AssertionError):
            grade([(0, .1), (1, .2)], 0, 0, 0)
