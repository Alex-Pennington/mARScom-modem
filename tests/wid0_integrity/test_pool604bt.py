# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import numpy as np

from pool604bt import choose, join


class TestPooledWords(unittest.TestCase):
    def test_equal_error_count_distinct_bits_and_shared_winner(self):
        a = [[0, 0], [1, 0]]
        b = [[0, 1], [0, 0]]
        words, member = join(np.array(a), np.array(b))
        self.assertEqual(words.tolist(), [[0, 0], [0, 1], [1, 0]])
        self.assertEqual(member.astype(int).tolist(), [[1, 1], [0, 1], [1, 0]])
        for score, expected in [([0., 1., 2.], [2, 1, 2]),
                                ([2., 0., 1.], [0, 0, 0])]:
            self.assertEqual([choose(np.array(score), m)
                              for m in (*member.T, member.any(1))], expected)

    def test_ambiguous_or_missing(self):
        for values in [[1., 1.], [1., 1.+1e-11], [1., np.nan], [np.inf, 1.]]:
            with self.assertRaises(ValueError):
                choose(np.array(values), np.array([True, True]))
        with self.assertRaises(ValueError):
            choose(np.ones(2), np.zeros(2, dtype=bool))
