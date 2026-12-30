# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from merge604ed import np, merge


class TestMerge(TestCase):
    def test_stock_retained(self):
        groups = [np.array([3, 4]), np.array([3, 6])]
        self.assertEqual(merge(groups, 2).tolist(), [2, 3, 4, 6])
        self.assertEqual(merge(groups, 4).tolist(), [3, 4, 6])
