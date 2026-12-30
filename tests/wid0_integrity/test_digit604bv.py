# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import numpy as np

from damage604bw import damage
from digit604bv import coherent, project, rescore, evaluate, digits
from influence604bx import influence
from substitute604bx import remove


class DigitTest(unittest.TestCase):
    def test_damage_is_paired(self):
        t = np.array([0, 0, 1, 1])
        self.assertEqual(damage(np.array([1, 0, 0, 1]), np.array([0, 1, 0, 1]), t),
                         (2, 2, 1, 1, 1))

    def test_joint_drop_with_edge_normalization(self):
        r = np.random.default_rng(60402)
        c = r.normal(size=(40, 4, 4))+1j*r.normal(size=(40, 4, 4))
        u = r.random((40, 4)) > .2
        a, b = r.integers(2, size=(2, 40))
        labels, other = digits(np.stack((a, b)))
        m = coherent(c, u, labels)
        np.testing.assert_allclose(project(m), rescore(c, u, labels), atol=1e-12)
        joint = influence(c, u, labels, a, b)[2]
        for j in (0, 8, 19, 32, 39):
            q = remove(c, u, labels, j)
            self.assertTrue(np.all(q[j] == 0))
            diff = (q[np.arange(40), other] - q[np.arange(40), labels]).sum()
            self.assertAlmostEqual(joint[j], diff/np.ptp(m, axis=1).sum())

    def test_exact_unique(self):
        t = np.random.default_rng(60401).integers(2, size=40)
        m = np.zeros((40, 4))
        m[np.arange(40), digits(t[None])[0]] = 1
        self.assertEqual(evaluate(m, project(m), t), (0, 0, True, 0, 0., 0.))
