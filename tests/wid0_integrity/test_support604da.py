# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from support604da import np, support


class TestSupport(unittest.TestCase):
    def test_all_required(self):
        for i in range(4):
            m = np.array([[0.]*4, [1.]*4])
            self.assertTrue(support(m)[1])
            m[1, i] = 1e-10
            self.assertFalse(support(m)[1])

    def test_pair_direction(self):
        m = np.arange(8).reshape(2, 4)
        np.testing.assert_array_equal(support(m)[0], [4]*4)
        self.assertFalse(support(m[::-1])[1])

    def test_nonfinite(self):
        with self.assertRaises(AssertionError):
            support(np.full((2, 4), np.nan))
