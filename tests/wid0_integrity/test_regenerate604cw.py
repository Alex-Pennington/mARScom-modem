# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from regenerate604cw import grade, order, pack, np


class TestRegenerate(unittest.TestCase):
    def test_bit_order(self):
        self.assertEqual(pack(np.eye(40, dtype=int))[[0, 39]].tolist(), [1, 1 << 39])

    def test_tie(self):
        self.assertEqual(order(np.array([4, 1, 7]), np.array([2, 3, 2])).tolist(), [1, 2, 0])

    def test_full_list_exclusion(self):
        self.assertEqual(grade([4095, 2047, 0], [0, 1023, 2047], 0, 2),
                         ((11, 0, 12), (0, 2, 0), 1, 1))
