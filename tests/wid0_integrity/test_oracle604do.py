# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from oracle604do import known_spacing, np, GRID


class TestKnownSpacing(unittest.TestCase):
    def test_separate_sign_maxima(self):
        q = np.zeros((48, 2))
        q[GRID == 4] = [0., 1.]
        q[GRID == 5] = [.75, .25]
        q[GRID == -5] = [.25, .5]
        self.assertEqual(known_spacing(q), -.25)

    def test_invalid(self):
        with self.assertRaises(AssertionError):
            known_spacing(np.full((48, 2), np.nan))
