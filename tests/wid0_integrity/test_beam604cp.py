# SPDX-License-Identifier: GPL-3.0-or-later
from collections import defaultdict
import unittest

from beam604cp import beam


class TestBeam(unittest.TestCase):
    def test_stop_on_equal(self):
        q = defaultdict(float)
        rows = list(beam(0, q, 1, {}))
        self.assertEqual(rows, [(0, [0], (0, None, None, [], 1))])

    def test_alternative_reaches_truth(self):
        # Only the second ranked child can reach 7 with two more edits of bits.
        q = defaultdict(float, {0: 1, 8: 3, 1: 2, 7: 5})
        self.assertEqual(list(beam(0, q, 7, {1: 2, 7: 0}, 1))[-1][2][-1], 4)
        self.assertEqual(list(beam(0, q, 7, {1: 2, 7: 0}, 2))[-1][2][-1], 0)

    def test_deduplicate_children(self):
        q = defaultdict(float, {0: 1, 3: 3, 5: 3, 7: 4})
        rows = list(beam(0, q, 7, {7: 0}))
        self.assertEqual(rows[1][1], [5, 3])
        self.assertEqual(rows[1][2][0], 1)
