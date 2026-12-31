# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import numpy as np

import nested604ka as k


class Nested(TestCase):
    def test_frozen_endpoint(self):
        base = np.zeros((2, 80))
        other = np.ones_like(base)
        mask = ~np.isin(k.q.cube.WIRE, k.e.s.DIGITS[2:])
        prior = base, other, other, base.copy(), mask
        self.assertEqual(list(np.flatnonzero(k.release(prior)[4] ^ mask)), [29, 58])
        prior[3][1, 29] = 1
        with self.assertRaises(ValueError):
            k.release(prior)
        with self.assertRaises(ValueError):
            k.release((base, other, other, base, ~mask))

    def test_extensions(self):
        groups = k.proposals(k.w.SETS, k.PATHS)
        self.assertEqual(len(groups), 34)
        self.assertEqual(sum(bool(set(ids) & set(k.NEW)) for ids in groups), 14)
        for sets in [(k.w.SETS[0],)*2, (k.w.SETS[0], k.w.SETS[1][:-1])]:
            with self.assertRaises(ValueError):
                k.proposals(sets, k.PATHS)

    def test_missing_or_unresolved(self):
        groups = k.proposals(k.w.SETS, k.PATHS)
        for rows in ([], [(groups[0], 'witness', [])], [(groups[1], 'excluded', [])]):
            with self.assertRaises(ValueError):
                k.check(None, None, groups, rows)
