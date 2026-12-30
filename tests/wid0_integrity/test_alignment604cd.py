# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from alignment604cd import expand, rank


class AlignmentTest(unittest.TestCase):
    def test_initial_repeat_expansion_and_ranking(self):
        pool = [0, 0] + list(range(1, 1536))
        def metric(w):
            s = 1/(1+w)
            return (s, s/2, s/3)
        rows = [(w, metric(w)) for w in pool + list(expand(pool[:8]))]
        result = rank(rows, pool, 1, 0)
        self.assertEqual(result[0], 1536)
        self.assertEqual(result[2], [2, 2])
        self.assertEqual(result[5], [2, 2, 2])
        self.assertEqual(result[9], .5)
        rows[1] = (0, (1., .4, .2))
        with self.assertRaises(AssertionError):
            rank(rows, pool, 1, 0)
