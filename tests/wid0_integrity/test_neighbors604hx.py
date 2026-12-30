# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from neighbors604hx import expand, measure


class Neighbors(unittest.TestCase):
    def test_paths_do_not_multiply_parents(self):
        self.assertEqual(measure([1]*1536, 0), (1,40,0,False,1,False))

    def test_two_parents(self):
        self.assertEqual(measure([1,2,2], 0), (2,78,2,False,2,True))
        self.assertEqual(expand([1,2])[2], {0,3})

    def test_control_and_edges(self):
        self.assertEqual(measure([0,1], 0), (2,78,0,True,0,True))
        self.assertEqual(measure([0], 1<<39)[4], 1)
        self.assertRaises(ValueError, expand, [1<<40])
        self.assertRaises(ValueError, expand, [-1])
