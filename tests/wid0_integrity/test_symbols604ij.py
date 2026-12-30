# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from symbols604ij import measure


class Symbol(unittest.TestCase):
    def test_joint_and_positions(self):
        rows = [(j, m, j%2, 0, int(m > j%4)) for j in range(40) for m in (1, 2, 3)]
        self.assertEqual(measure(rows, 0), (60, 120, 60, 20, (10, 10, 10, 10),
                                            tuple(range(0, 40, 4))))
        with self.assertRaises(ValueError):
            measure(rows[:-1], 0)
        with self.assertRaises(ValueError):
            measure(rows[::-1], 0)
