# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from radius604dz import distance


class TestRadius(TestCase):
    def test_boundary(self):
        self.assertEqual(distance(1, 2, 3), 2)
        self.assertEqual(distance(7, 7, 0), 3)
        self.assertEqual(distance(7, 0, 0), 3)
        self.assertEqual(distance(7, 7, 7), 0)
