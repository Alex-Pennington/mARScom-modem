# SPDX-License-Identifier: GPL-3.0-or-later
from itertools import combinations
from unittest import TestCase

import numpy as np

import frontier604jn as n


class Frontier(TestCase):
    def test_masks(self):
        a = np.ones((1, 80))
        mask = n.q.cube.WIRE < 31
        x, y = n.ends((a, a, -a, 2*a, mask), 0)
        self.assertEqual(x, np.where(mask, -1, 1).tolist())
        self.assertEqual(y, np.where(mask, 2, 1).tolist())
        bad = mask.copy()
        bad[0] = False
        bad[np.flatnonzero(~mask)[0]] = True
        with self.assertRaises(ValueError):
            n.ends((a, a, a, a, bad), 0)

    def test_frontier(self):
        def solve(ids):
            return ('excluded' if {1, 2} <= set(ids) else 'unique'), 0, None
        levels, stats = n.frontier(range(4), solve)
        self.assertEqual(stats, {2: (6, 5), 3: (2, 2), 4: (0, 0)})
        self.assertEqual(levels[3], {(0, 1, 3), (0, 2, 3)})
        for tag in ('open', 'excluded', 'unique'):
            with self.assertRaises(ValueError):
                n.frontier(range(4), lambda ids: (tag, 0, None))

    def test_challenges(self):
        levels = {k: set(combinations([0, 1, 2], k)) for k in (2, 3)}
        found = {279: [6], 280: [7], 1500: [8]}
        rows = [((ids, i, w), 'witness' if i == 280 else 'excluded', [])
                for k, group in n.GROUPS.items() for ids in levels[k]
                for i in group for w in found[i]]
        self.assertEqual(len(n.remaining(levels, found, rows)), 4)
        for wrong in (rows[:-1], rows[1:]+[rows[1]], [(rows[0][0], 'open', [])]+rows[1:],
                      [(rows[0][0], 'witness', [])]+rows[1:]):
            with self.assertRaises(ValueError):
                n.remaining(levels, found, wrong)

    def test_fourth_direction(self):
        def end(data, path):
            a = [s-t for s, t in zip(n.q.wire(2), n.q.wire(3))]
            coded = [a[11*k % 80] for k in range(80)]
            return coded, coded
        args = (None, 0, (1, 2), 4, 2)
        proof = [(1, 366, 3, 2)]
        n.q.confirm(*args, proof, end, 280, extra=(366, 3))
        for extra in (None, (366, 4), (366, 2), (280, 3), (1, 3)):
            with self.assertRaises(ValueError):
                n.q.confirm(*args, proof, end, 280, extra=extra)
        with self.assertRaises(ValueError):
            n.q.confirm(*args, [(1, 366, 2, 3)], end, 280, extra=(366, 3))
