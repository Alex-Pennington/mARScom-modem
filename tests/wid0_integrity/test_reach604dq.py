# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from reach604dq import grade


class TestReach(TestCase):
    def test_retained_start(self):
        rows = [31]*8+[0]
        self.assertEqual(grade(rows, 0), (0, 5, 9, True))

    def test_two_edits(self):
        rows = [31]*7+[3, 1]
        self.assertEqual(grade(rows, 0), (1, 2, 8, True))
        self.assertEqual(grade([31]+rows, 0), (1, 5, 9, False))

    def test_unreachable(self):
        self.assertEqual(grade([7]*8, 0), (3, 3, None, False))
