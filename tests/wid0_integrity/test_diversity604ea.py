# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from diversity604ea import grade


class TestDiversity(TestCase):
    def test_rank(self):
        self.assertEqual(grade([1, 7, 4], 7), (2, 0, 2))
        self.assertEqual(grade([1, 7, 4], 6), (3, 1, None))
