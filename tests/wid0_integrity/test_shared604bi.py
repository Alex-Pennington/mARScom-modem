# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from unittest.mock import patch
from shared604bi import compare, np


class TestShared(unittest.TestCase):
    @patch('shared604bi.features', side_effect=lambda c, pool: pool.astype(float))
    def test_shared_wrong(self, _):
        a = np.eye(4, dtype=int)
        n, triple, truth, errors, agree, top, overlap = compare(
            None, a[0], np.array([1., 2., 3., 4.]), a[:2], a[[1, 3]], a[[0, 3]])
        self.assertEqual((n, triple, truth), (1, 0, [1, 0, 1, 0]))
        self.assertEqual(errors[-1], [2])
        self.assertEqual((agree, top, overlap), (True, 1, 0))

    @patch('shared604bi.features', side_effect=lambda c, pool: pool.astype(float))
    def test_tied_leaders(self, _):
        a = np.eye(4, dtype=int)
        n, triple, truth, errors, agree, top, overlap = compare(
            None, a[0], np.ones(4), a[:2], a[[1, 3]], a[[0, 3]])
        self.assertFalse(agree)
        self.assertEqual(errors[-1], [0, 2, 2])
        self.assertEqual(top, 1)
