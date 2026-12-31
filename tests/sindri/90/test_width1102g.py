# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import width1102g as w


class Width(TestCase):
    def test_same_symbols(self):
        for n in w.LENGTHS:
            start = (n-2)*36
            frames = [start+9, start+27]
            self.assertEqual(w.check_support('split', start, frames, n), ((0, 2), (1, 1)))
            with self.assertRaises(ValueError):
                w.check_support('split', start, [start+9, start+28], n)

    def test_frame_multiplicity_and_end(self):
        self.assertEqual(w.counted([31, 31, 32, 33, 34, 65, 66, 67, 68], 2, 34),
                         (31, 31, 34, 65))
        self.assertEqual(w.support([31, 31, 68], 2, 34), (2, 0))
        with self.assertRaises(ValueError):
            w.support([0], 8, 34)

    def test_strict_pairs(self):
        group = {'exact': [(True, 0)]*4, 'split': [(False, 2)]*2+[(True, 2)]*2,
                 'first': [(False, 5)]*4, 'next': [(True, 3)]*2+[(False, 3)]*2}
        records = {n: group for n in w.LENGTHS}
        self.assertEqual(w.verify(records), {'exact': 12, 'credited': 12, 'rejected': 24})
        for bad in [group['split'][:3], group['split'][::-1], [(False, 0)]*2+[(True, 2)]*2]:
            with self.assertRaises(ValueError):
                w.verify(records | {19: group | {'split': bad}})
