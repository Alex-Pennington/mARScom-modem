# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import conflict604jt as c


class Conflicts(TestCase):
    def test_mask_and_census(self):
        paths = (10, 20, 30, 40)
        conflicts = [(10, 30), (20, 40)]
        self.assertEqual(c.census(paths, conflicts, 1), {2: 4})

        def solve(ids):
            for k in conflicts:
                if set(k) <= set(ids):
                    return k, None
            return None, [1]

        self.assertEqual(c.search(paths, 1, solve, 0)[:2], (1, 4))
        self.assertEqual(c.search(paths, 1, solve, 1)[:2], (1, 3))
        self.assertEqual(c.search(paths, 1, solve)[:2], (2, 2))
        self.assertEqual(c.search(paths, 2, solve)[:2], (2, 2))

    def test_invalid(self):
        for used in [(), (0, 0), (10,)]:
            with self.assertRaises(ValueError):
                c.search((0, 1, 2), 1, lambda ids: (used, None))
            with self.assertRaises(ValueError):
                c.census((0, 1, 2), [used], 1)
        with self.assertRaises(ValueError):
            c.search((1, 2), 1, lambda ids: ((1,), [0]))

    def test_wire(self):
        x = [0]*80
        for j, (a, b) in enumerate(zip(c.q.wire(1), c.q.wire(0))):
            x[51*j % 80] = a-b

        def check(terms, y=x):
            return c.conflict(None, 0, (5, 6), terms, lambda d, i: (x, y))

        row = (1, 5, 0, 1)
        self.assertEqual(check([row]), (5,))
        with self.assertRaises(c.NonpositiveMargin):
            check([row], [-v for v in x])
        for bad in [(0, 5, 0, 1), (1, 7, 0, 1), (1, 5, 1, 0), (1, 5, 0, 0)]:
            with self.assertRaises(ValueError):
                check([bad])
