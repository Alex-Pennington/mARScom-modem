# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from blind604di import GRID, choose, np


class TestBlind(unittest.TestCase):
    def test_grid(self):
        self.assertEqual(set(GRID), set(range(-24, 25))-{0})
        self.assertEqual(len(GRID), 48)

    def test_per_word_delay(self):
        scores = np.zeros((48, 2))
        scores[GRID == -24, 0] = .875
        scores[GRID == 24, 1] = .625
        self.assertEqual(choose(scores), ([-24, 24], -.25))
        self.assertEqual(choose(scores[:, ::-1]), ([24, -24], .25))

    def test_bad_grid(self):
        with self.assertRaises(AssertionError):
            choose(np.ones((47, 2)))
        with self.assertRaises(AssertionError):
            choose(np.full((48, 2), np.nan))
