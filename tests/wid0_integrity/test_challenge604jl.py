# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import numpy as np

import challenge604jl as q


class Challenge(TestCase):
    def test_independent_encoder(self):
        words = [0, 1, 1 << 39, (1 << 40)-1, 0x01928cdfff, 0xa745cab441]
        for w, signs in zip(words, q.cube.signs(words), strict=True):
            self.assertEqual(q.wire(w), list(signs[q.joint.j.d.c.ORDER]))

    def test_direction(self):
        # Word zero scores strictly higher than word one everywhere.
        a = np.ones((280, 80))
        views = (a, None, a, a, q.cube.WIRE < 29)
        args = (views, 1, (0, 1, 2), 1, 0)
        q.confirm(*args, [(1, 279, 1, 0)])
        q.confirm(*args, [(1, 2, 1, 0)])
        for bad in [(1, 279, 0, 1), (1, 2, 0, 1), (1, 3, 1, 0),
                    (1, 2, 1, 1), (0, 2, 1, 0), (-1, 279, 1, 0)]:
            with self.assertRaises(ValueError):
                q.confirm(*args, [bad])

    def test_strict_only(self):
        a = np.zeros((280, 80))
        views = (a, None, a, a, q.cube.WIRE < 29)
        with self.assertRaises(ValueError):
            q.confirm(views, 1, (0, 1, 2), 1, 0, [(1, 279, 1, 0)])

    def test_nontrivial_joint_certificate(self):
        # Each block is feasible separately but the pair is incompatible.
        u, v = q.cube.signs([1, 2])
        a = np.zeros((280, 80))
        b = a.copy()
        a[0], b[0] = u, v*2
        a[279], b[279] = v*2, u
        # Keep the frozen digits neutral so the contradiction is joint only.
        a[:, q.cube.WIRE >= 29] = 0
        b[:, q.cube.WIRE >= 29] = 0
        views = a, None, a, b, q.cube.WIRE < 29
        constraints = [q.build(views, i, 1, [2]) for i in (0, 279)]
        for left, right, delta, *_ in constraints:
            self.assertLess(q.cube.lower(left, right, delta[0]), 0)
        status, proof = q.strict(views, constraints, 1, (0,))
        self.assertEqual(status, 'excluded')
        q.confirm(views, 1, (0, 1, 2), 1, 2, proof)
