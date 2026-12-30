# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from novel604cy import novel, original, np


class TestNovel(unittest.TestCase):
    def test_exclusions_and_overlap(self):
        self.assertEqual(novel([1, 2, 3, 4], [2, 4, 5, 7], {1, 5}, 3), [2, 4, 3])

    def test_empty_streams(self):
        self.assertEqual(novel([], [4, 3, 2], {3}), [4, 2])
        self.assertEqual(novel([0], [1], {0, 1}), [])

    def test_native_before_deduplication(self):
        z = dict(ids=np.array([10]*1537+[11]*6560+[10]+[12]*820),
                 pool=np.array([10]*1537))
        self.assertEqual(original(z), {10, 11})
