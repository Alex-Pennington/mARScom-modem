# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from integer604bg import count, np, digits


class ExactRank(unittest.TestCase):
    def test_tie(self):
        bits = np.zeros(40, dtype=int)
        self.assertEqual(count(bits, np.zeros(80)), (1, 2**34))
        other = bits.copy()
        other[9] = 1
        code = digits(other[None])[0]
        mask = np.column_stack((code//2, code % 2)).ravel().astype(bool)
        soft = np.ones(80)
        soft[mask] = 0
        self.assertEqual(count(bits, soft), (1, 2))
        # One small exact term breaks this tie, even though rounding
        # the complete score to binary64 would hide the difference.
        soft[np.flatnonzero(mask)[0]] = -2.0**-62
        self.assertEqual(count(bits, soft), (2, 2))
