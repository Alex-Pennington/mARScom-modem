# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import numpy as np

from cw63_word import infer, reference


class WordCheck(unittest.TestCase):
    def test_payload_order(self):
        # Encode with direct delays rather than receiver state numbers.
        u = np.random.default_rng(63).integers(2, size=(12, 40))
        coded = np.empty((len(u), 80), dtype=int)
        for j in range(40):
            for n, taps in enumerate(((0, 2, 3, 5, 6), (0, 1, 2, 3, 6))):
                coded[:, ((2*j+n)*11) % 80] = sum(u[:, (j+6-d) % 40] for d in taps) % 2
        metric = np.eye(4)[2*coded[:, ::2]+coded[:, 1::2]]
        metric[:, 11, :] = 0
        self.assertEqual(reference(metric), [int(''.join(map(str, row)), 2) for row in u])

    def test_invalid_evidence(self):
        with self.assertRaises(ValueError):
            reference(np.ones((2, 39, 4)))
        with self.assertRaises(ValueError):
            reference(np.full((1, 40, 4), np.nan))
        for w in (-1, 1 << 40):
            with self.assertRaises(ValueError):
                infer(None, 0, w, None, None)
