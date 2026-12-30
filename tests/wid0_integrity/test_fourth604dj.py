# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from unittest.mock import patch
from fourth604dj import roster, decide


class TestFourth(unittest.TestCase):
    def test_boundary(self):
        self.assertEqual(decide(3, 4, -1e-10), 4)
        self.assertEqual(decide(3, 4, -2e-10), 3)
        self.assertEqual(decide(3, 4, 1.), 4)
        with self.assertRaises(AssertionError):
            decide(3, 4, float('nan'))

    def test_position(self):
        rows = [[[i]] for i in range(6)]
        with patch('fourth604dj.cells', return_value=[(2, -3, 'WWW', rows)]):
            self.assertEqual(roster(None), [(2, rows[3])])
            self.assertEqual(roster(None, 5), [(2, rows[4])])

    def test_disjoint(self):
        rows = [[[i]] for i in (1, 2, 3, 2)]
        with patch('fourth604dj.cells', return_value=[(1, -5, 'WWW', rows)]):
            with self.assertRaises(AssertionError):
                roster(None)
