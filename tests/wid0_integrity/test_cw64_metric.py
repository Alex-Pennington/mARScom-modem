# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import numpy as np

from cw64_metric import closed, objective, soft


class ClosedPath(unittest.TestCase):
    def test_bit_signs(self):
        scores = np.tile(np.eye(4), (10, 1))
        self.assertEqual(objective(soft(scores), np.arange(40) % 4), 80.)
        self.assertEqual(objective(soft(scores), 3-np.arange(40) % 4), -80.)

    def test_ties(self):
        self.assertEqual(closed(np.zeros((40, 2))), (0, 0.))

    def test_direct_delays(self):
        rng = np.random.default_rng(643)
        for _ in range(4):
            u = rng.integers(2, size=40)
            bits = np.empty(80, dtype=int)
            for j in range(40):
                for k, taps in enumerate(((0, 2, 3, 5, 6), (0, 1, 2, 3, 6))):
                    bits[((2*j+k)*11) % 80] = sum(u[(j+6-d) % 40] for d in taps) % 2
            bits[7] ^= 1
            self.assertEqual(closed((1-2*bits).reshape(40, 2)),
                             (int(''.join(map(str, u)), 2), 78.))
