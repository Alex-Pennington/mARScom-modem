# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from fractions import Fraction as Q
from bounds604fx import Constraint, limits, constraints


class Scale(TestCase):
    def test_open_upper(self):
        self.assertEqual(limits([Constraint(Q(1),Q(2),True,())]),
                         (Q(0),False,Q(1,2),False))

    def test_closed_point_and_disjoint(self):
        lower=Constraint(Q(-1),Q(-2),False,())
        upper=Constraint(Q(1),Q(2),False,())
        self.assertEqual(limits([lower,upper]),(Q(1,2),True,Q(1,2),True))
        self.assertIsNone(limits([lower,Constraint(Q(1),Q(2),True,())]))
        self.assertIsNone(limits([lower,Constraint(Q(1),Q(4),False,())]))

    def test_equal_frequency(self):
        def interval(n,single):
            return limits(constraints(1,'a',dict(a=2,b=n),dict(a=(1,1),b=(1,1)),single))
        self.assertIsNotNone(interval(2,False))
        self.assertIsNone(interval(2,True))
        self.assertIsNone(interval(3,True))
        self.assertIsNone(interval(3,False))
        self.assertIsNotNone(interval(1,True))

    def test_weak_lower_bound(self):
        self.assertEqual(limits([Constraint(Q(-2),Q(-3),False,())]),
                         (Q(2,3),True,Q(1),True))
