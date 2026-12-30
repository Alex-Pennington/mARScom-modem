# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from outside604eq import np, compare, winner


class TestOutside(TestCase):
    def test_endpoints_excluded(self):
        s = np.tile(np.array([4., 3., 2., 1.]), (4, 1))
        s[0, 1] = 1e6
        s[1, 0] = -1e6
        a, b = compare(s)
        self.assertEqual(a[0, 1], 1.)
        self.assertEqual(b[0, 1], 1.)
        self.assertIsNone(winner(a))

    def test_dissent(self):
        s = np.tile(np.array([4., 3., 2., 1.]), (4, 1))
        s[2, 0] = 2.5
        a, b = compare(s)
        self.assertIsNone(winner(a))
        self.assertEqual(winner(b), 0)
        self.assertIsNone(winner(compare(np.zeros((4, 4)))[1]))
