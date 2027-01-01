# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
import cw11
import cw12


class TestCW12(unittest.TestCase):
    def test_no_held_out_overlap(self):
        occupied = {n for g in (0, 1, 2) for n, m in cw11.roster(g)}
        self.assertEqual({26127604}, {n for n, m in cw12.roster(0)})
        for g, seeds in [(1, {26127904, 26128004}), (2, {26128104, 26128204})]:
            cases = list(cw12.roster(g))
            self.assertFalse(seeds & occupied)
            self.assertEqual(seeds, {n for n, m in cases})
            self.assertEqual(len(set(cases)), 18)
            occupied.update(seeds)
