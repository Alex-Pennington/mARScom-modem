# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import numpy as np

from cw64_timing import OFFSETS, bank, select


class ShiftedTime(unittest.TestCase):
    def test_alternation(self):
        for target in (0, 1):
            m = np.zeros((49, 40, 4))
            m[13, 1-target::2, 1] = .7
            m[:, target::2, :] = np.nan
            self.assertEqual(select(m, target), 13)

    def test_tie(self):
        m = np.zeros((49, 40, 4))
        self.assertEqual(OFFSETS[select(m, 0)], 0)
        m[[19, 29], :, :] = 1
        self.assertEqual(OFFSETS[select(m, 1)], -5)

    def test_injected_delays(self):
        rng = np.random.default_rng(421)
        p = rng.standard_normal((40, 4, 64))
        p /= np.linalg.norm(p, axis=2, keepdims=True)
        x = np.zeros((40, 128))
        x[0::2, 8:72] = p[0::2, 2]
        x[1::2, 56:120] = p[1::2, 1]
        m = bank(x.ravel(), 0, 0, p)
        self.assertEqual(OFFSETS[select(m, 0)], 24)
        self.assertEqual(OFFSETS[select(m, 1)], -24)
        with self.assertRaises(ValueError):
            bank(x.ravel()[:-1], 0, 0, p)
