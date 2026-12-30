# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from prior604dm import np, GRID, prior_check


class TestPrior(unittest.TestCase):
    def test_causal(self):
        q = np.zeros((48, 2))
        q[GRID == 4] = [1, .1]
        q[GRID == -20] = [.1, .7]
        self.assertEqual(prior_check(q, None)[::3], (-20, True))
        self.assertFalse(prior_check(q, -20)[3])
        q[GRID == 20] = [.8, .1]
        self.assertTrue(prior_check(q, -20)[3])
        self.assertEqual(prior_check(q, -20), prior_check(q, 20))

    def test_no_relaxation(self):
        q = np.zeros((48, 2))
        q[GRID == 4] = [1, .1]
        self.assertFalse(prior_check(q, -20)[3])
        q[GRID == 20] = [.2, 1]
        self.assertFalse(prior_check(q, 4)[3])
        with self.assertRaises(AssertionError):
            prior_check(q, 0)
