# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from spacing604dh import margins, np


class TestSpacing(unittest.TestCase):
    def test_separate_maxima(self):
        q = np.array([[1, 3], [5, 3], [2, 7], [8, 1]])
        self.assertEqual(margins(q).tolist(), [2, -2, 5, -7, -1])

    def test_tie(self):
        self.assertEqual(margins(np.ones((4, 2))).tolist(), [0]*5)

    def test_nonfinite(self):
        with self.assertRaises(AssertionError):
            margins(np.full((4, 2), np.nan))
