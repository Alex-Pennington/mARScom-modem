# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import eight604kd as d


class Eights(TestCase):
    def setUp(self):
        self.a, self.b = tuple(range(8)), tuple(range(1, 9))
        self.groups = [self.a, self.b]
        self.rows = [((a, 748, i), 'excluded', ()) for a in self.groups for i in (1, 2)]

    def test_partial_substitute(self):
        self.assertEqual(d.vulnerable(self.groups, 748, {748: [1, 2]}, self.rows), [])
        self.rows[2] = ((self.b, 748, 1), 'witness', ())
        self.assertEqual(d.vulnerable(self.groups, 748, {748: [1, 2]}, self.rows), [self.b])

    def test_reject_gap(self):
        for rows in [self.rows[1:], self.rows+self.rows[:1],
                     self.rows[:-1]+[(self.rows[-1][0], 'open', ())]]:
            with self.assertRaises(ValueError):
                d.vulnerable(self.groups, 748, {748: [1, 2]}, rows)

    def test_reject_overlap(self):
        for j in (1, 366):
            with self.assertRaises(ValueError):
                d.vulnerable([self.a], j, {j: [1]}, [((self.a, j, 1), 'excluded', ())])
