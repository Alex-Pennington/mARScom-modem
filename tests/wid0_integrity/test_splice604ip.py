# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import numpy as np

from splice604ip import masks, score_path, signs


class Splice(TestCase):
    def test_both_directions_and_bit_order(self):
        m = masks()
        self.assertEqual(m.shape, (78, 80))
        self.assertTrue(np.array_equal(m[:39], ~m[39:]))
        for j, row in enumerate(m[:39], 1):
            # Inverse of 11 modulo 80 is 51.
            wire = row[np.arange(80)*51 % 80]
            self.assertEqual(wire.tolist(), [True]*(2*j)+[False]*(80-2*j))

    def test_strict_and_tied(self):
        ref, wrong = signs([0, 1]).astype(float)
        choices = np.array([[True]*80, [False]*80])
        delta = (wrong-ref)[None, :]
        self.assertEqual(score_path(0, delta, ref, wrong, choices), ['unique', 'excluded'])
        self.assertEqual(score_path(0, delta, ref*0, ref, choices), ['tied', 'unique'])
        self.assertEqual(score_path(0, delta*0, wrong, ref, choices), ['other', 'unique'])
