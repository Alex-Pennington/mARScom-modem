# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import numpy as np

import release604kh as h


class RawEndpoint(TestCase):
    def test_both_positions(self):
        base = np.zeros((2, 80))
        full = np.ones_like(base)
        mask = ~np.isin(h.q.cube.WIRE, h.s.DIGITS[3:])
        prior = base, full, base.copy(), full, mask
        upgraded = h.release(prior)
        self.assertEqual(list(np.flatnonzero(mask ^ upgraded[-1])), [28, 79])
        with self.assertRaises(ValueError):
            h.release(upgraded)
        for j in (28, 79):
            prior[2][1, j] = 1
            with self.assertRaises(ValueError):
                h.release(prior)
            prior[2][1, j] = 0

    def test_unambiguous_extremes(self):
        self.assertEqual(h.possible([8, 12], [(True, 1), (False, 1)]), {8})
        for ids, rows in [([8], []), ([8], [(True, 2)]), ([8, 8], [(True, 1)]*2)]:
            with self.assertRaises(ValueError):
                h.possible(ids, rows)

    def test_same_count_swapped_path(self):
        old = set(h.k.PATHS) | set(range(22))
        new = old | set(h.NEW)
        checked = dict.fromkeys(h.k.PATHS, 'unique')
        checked.update(dict.fromkeys(range(22), 'single'))
        checked.update(dict.fromkeys(h.NEW[:2], 'single'))
        checked.update(dict.fromkeys(h.NEW[2:], 'mixture'))
        self.assertEqual(len(h.access(old, new, checked)), 31)
        checked[0], checked[87] = checked[87], checked[0]
        with self.assertRaises(ValueError):
            h.access(old, new, checked)

    def test_exclusion_required(self):
        for status in ('open', 'witness'):
            with self.assertRaisesRegex(ValueError, 'full tally'):
                h.check(None, None, tuple(range(31)), lambda ids: (status, None))
