# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import joint604jj as m


class SameBlend(TestCase):
    def test_joint_exclusion(self):
        # Neither affine margin is always positive but the weighted sum is.
        x = [1]+[0]*79
        def term(a, b):
            return 1, [a]+[0]*79, [b]+[0]*79, x
        self.assertFalse(m.exclusion([term(-1, 2)]))
        self.assertFalse(m.exclusion([term(2, -1)]))
        self.assertTrue(m.exclusion([term(-1, 2), term(2, -1)]))
        self.assertFalse(m.exclusion([term(-2, 2), term(2, -2)]))

    def test_simple_witness(self):
        a = [int(x) for x in m.cube.signs([1])[0]]
        b = [int(x) for x in m.cube.signs([2])[0]]
        result = m.optimize(1, {0: (a, b), 1: (a, b)}, [2])
        self.assertEqual(result[0], 'unique')

    def test_impossible_shared(self):
        a = [int(x) for x in m.cube.signs([1])[0]]
        b = [int(x)*2 for x in m.cube.signs([2])[0]]
        result = m.optimize(1, {0: (a, b), 1: (b, a)}, [2])
        self.assertEqual(result[0], 'excluded')

    def test_invalid(self):
        with self.assertRaises(ValueError):
            m.exclusion([])
        with self.assertRaises(ValueError):
            m.optimize(1, {}, [1])
