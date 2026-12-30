# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from edits604ii import sensitivity


class Edits(unittest.TestCase):
    def test_position_and_joint_counts(self):
        anchor = (0, 1, 0, 0)
        edits = [(j, 1 << (39-j), j%2, 0, j%4) for j in range(40)]
        self.assertEqual(sensitivity(anchor, edits, 0), (False, True, 20, 40, 10, 10, 10, 0, 2))
        for bad in (edits[:-1], [(0, 1, 0, 0, 0)] + edits[1:]):
            with self.assertRaises(ValueError):
                sensitivity(anchor, bad, 0)
        with self.assertRaises(ValueError):
            sensitivity(anchor, edits, 1)

    def test_coded_extent(self):
        from local604ih import encode, np
        changes = encode([1 << j for j in range(40)])
        self.assertEqual(list(np.count_nonzero(changes, axis=1)), [10]*40)
