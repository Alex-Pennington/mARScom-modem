# SPDX-License-Identifier: GPL-3.0-or-later
from itertools import combinations
from unittest import TestCase

import numpy as np

import release604jm as m


class Extra(TestCase):
    def test_frozen(self):
        a = np.ones((1, 80))
        mask = m.q.cube.WIRE < 30
        x, y = m.ends((a, a, -a, 2*a, mask), 0)
        self.assertEqual(x, np.where(mask, -1, 1).tolist())
        self.assertEqual(y, np.where(mask, 2, 1).tolist())
        with self.assertRaises(ValueError):
            m.ends((a, a, -a, 2*a, ~mask), 0)

    def test_exhaustive_keys(self):
        access = dict(m.j.EXPECTED)
        paths = [i for i, tag in access.items() if tag == 'unique']
        rivals = {279: [1, 2, 3], 280: [3, 4], 1500: [5]}
        args = (27, access, {i: ('direct', []) for i in range(175)},
                0, rivals, (paths[:3], 22), (paths[:1], 57))
        rows = [(n, i, ids, w, 'excluded') for n in [2, 3] for ids in combinations(paths, n)
                for i, group in rivals.items() if i != 279 or n == 3 for w in group]
        self.assertEqual(sum(m.verify(*args, rows).values()), 165)
        for invalid in [rows[:-1], rows[1:]+[rows[1]], rows[1:]+[(*rows[0][:-1], 'open')]]:
            with self.assertRaises(ValueError):
                m.verify(*args, invalid)

    def test_old_mask_rejected(self):
        a = np.ones((1, 80))
        with self.assertRaises(ValueError):
            m.release((a, a, a, a, m.q.cube.WIRE < 29))
