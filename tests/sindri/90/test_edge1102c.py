# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import edge1102c as e


class Boundaries(TestCase):
    def test_frame_budget(self):
        for lines in (88, 198):
            self.assertEqual([e.width(lines, n) for n in
                              (35*lines-1, 35*lines, 36*lines-1, 36*lines, 40*lines)],
                             [34, 35, 35, 36, 36])
        with self.assertRaises(ValueError):
            e.width(0, 3167)

    def test_tail_and_line_end(self):
        pos = [40*f for f in (32, 33, 34, 35, 36, 67, 68, 69, 70)]
        self.assertEqual(e.support(pos, 2, 35), 4)
        self.assertEqual(e.support(pos, 2, 35, 0), 8)
        self.assertEqual(e.support(pos, 2, 36), 6)

    def test_adjacent_cancellation(self):
        self.assertEqual(e.combine([3, 6, 1]), [0, 3, 6, 5, 1, 2, 7, 4])
        with self.assertRaises(ValueError):
            e.adjacent('600S', 135, {})

    def test_suffix_in_bits(self):
        self.assertEqual([(8*n-((n//(b//8)*35)//36+1)*b) for n, b in
                          [(2178, 90), (4356, 180), (3960, 360)]], [54, 108, 720])
