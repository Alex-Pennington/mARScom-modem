# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import numpy as np

from region604bz import prefix, verify


class RegionTest(unittest.TestCase):
    def test_prefix_ignores_unsent_suffix(self):
        self.assertEqual(prefix('fa01', ''), (0, 0))
        self.assertEqual(prefix('fa01', 'f0'), (8, 2))
        self.assertEqual(prefix('fa01', 'fa01ff'), (16, 0))

    def test_filter_memory_and_closure(self):
        w = np.array([[0., 0., 0.], [1., .25, 0.],
                      [0., 2., 1.], [1., 2.25, 1.]])
        self.assertEqual(verify(w, 1), 0.)
        with self.assertRaises(AssertionError):
            verify(w[[0, 2, 1, 3]], 1)
        w[3, 2] += .01
        with self.assertRaises(AssertionError):
            verify(w, 1)
