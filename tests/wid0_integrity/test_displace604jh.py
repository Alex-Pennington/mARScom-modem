# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from unittest.mock import patch

import numpy as np

import displace604jh as h


class Displacement(TestCase):
    def test_minimum_and_frozen(self):
        a, b = np.random.default_rng(18).integers(-4, 5, (2, 1, 80))/8
        free = h.g.j.cube.WIRE < 29
        views = a, None, a, b, free
        target = 0x83aa7122ef
        sign = h.g.d.c.signs([target])[0]
        row = h.displace(views, 0, target)
        for k, idx in enumerate(h.g.d.c.ORDER.reshape(40, 2)):
            expected = sign[idx] @ a[0, idx]
            if k < 29:
                expected = min(expected, sign[idx] @ b[0, idx])
            self.assertEqual(sign[idx] @ row[idx], expected)

    def test_no_duplicate_when_exhausted(self):
        groups = {i: {0: None} for i in range(6)}
        with patch.object(h, 'displace', return_value=None):
            r, pairs = h.improve(groups, 2, None, lambda k, v: [(0, 1)]*6)
        self.assertEqual(r, [(6, 5, 6, 1, 1)])
        self.assertEqual(len(pairs), 5)

    def test_invalid(self):
        for invalid in [[(0, 2)]*6, [(2, 1)]*6, []]:
            groups = {i: {0: None} for i in range(6)}
            with patch.object(h, 'displace', return_value=None):
                with self.assertRaises(ValueError):
                    h.improve(groups, 2, None, lambda k, v: invalid)
