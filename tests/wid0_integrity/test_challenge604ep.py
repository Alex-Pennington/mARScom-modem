# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from challenge604ep import constraints, witness


class TestConflicts(TestCase):
    def test_union(self):
        rows = [('exact', 0, True, 1., (.2, .8)),
                ('first', 4, False, 2., (.1, .5)),
                ('second', 2, False, -1., (.4, .9))]
        self.assertFalse(constraints(rows)[2])
        self.assertIsNone(witness([(e == 0, ab) for _, e, _, _, ab in rows]))

    def test_single(self):
        rows = [('a', 0, True, 1., (.1, .8)),
                ('b', 0, True, 1., (.2, .7)),
                ('c', 2, False, 1., (.2, .7))]
        left, right, bad = constraints(rows)
        self.assertEqual((left[0], right[0], bad), ('b', 'b', ['c']))
