# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from quarters604gc import Q,certify,verify


class Feasibility(TestCase):
    def test_positive(self):
        feasible,_,values=certify([[2,-1],[-1,2]])
        self.assertTrue(feasible)
        self.assertGreater(min(values),0)

    def test_negative_and_boundary(self):
        for b in (-1,-2):
            feasible,_,values=certify([[1,b],[b,1]])
            self.assertFalse(feasible)
            self.assertLessEqual(max(values),0)

    def test_check_integer_certificates(self):
        self.assertEqual(verify([[2,-4],[-2,1]],[1,2]),[Q(-2,3),Q(-2,3)])
        for weights in ([0,0],[-1,2],[1,0.5],[2]):
            with self.assertRaises(ValueError):
                verify([[1],[2]],weights)
        with self.assertRaises(ValueError):
            verify([[1,2],[3]],[1,1])
