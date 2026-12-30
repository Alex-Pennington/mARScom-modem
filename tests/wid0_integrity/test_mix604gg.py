# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from mix604gg import bounds,limits,Q


class Mixture(TestCase):
    def test_strict_endpoints(self):
        lo=bounds(-2,3,())
        hi=bounds(6,-1,())
        self.assertEqual(limits([lo,hi]),(Q(1,4),False,Q(3,4),False))
        self.assertFalse(lo.passes(Q(1,4)))
        self.assertFalse(hi.passes(Q(3,4)))

    def test_incompatible(self):
        self.assertIsNone(limits([bounds(-6,1,()),bounds(2,-3,())]))

    def test_already_winning(self):
        for a in (Q(0),Q(1,2),Q(1)):
            self.assertTrue(bounds(1,1,()).passes(a))
