# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from unittest.mock import patch

import numpy as np

import shared604iy as s


class Shared(TestCase):
    def test_independent_sum(self):
        a, b = np.random.default_rng(93).integers(-8, 9, (2, 7, 80))/16
        target = 0x22bcc5def1
        sign = s.c.signs([target])[0]
        d = [0]*40
        for i in range(80):
            d[(i*11 % 80)//2] += sign[i]*(sum(b[:, i])-sum(a[:, i]))
        self.assertEqual(s.shared(target, a, b).tolist(), [x > 0 for x in d])

    def test_exact_tie(self):
        a = np.ones((2, 80))
        b = np.array([a[0]*2, a[1]*0])
        self.assertFalse(s.shared(1, a, b).any())

    def test_pairing(self):
        rows = [(2, 1)]*24+[(1, 1)]*1512
        winners = [1]*12+[2]*15+[3]*1509
        self.assertEqual(s.support(2, 1, winners, rows), (15, 2, 12, 3, 12, 12))
        with self.assertRaises(ValueError):
            s.support(2, 1, winners[:-1], rows)

    def test_verification(self):
        with patch.object(s.c.vote.depth, 'rank', return_value=[(0, 2)]):
            with self.assertRaises(ValueError):
                s.verify(None, [0], [[1]*80])
        with self.assertRaises(ValueError):
            s.verify(None, [0], [])
