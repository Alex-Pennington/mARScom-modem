# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from native604fk import selections


class Selection(TestCase):
    def test_power_uses_prior_cutoff(self):
        s=[0.0]*49
        s[6::3]=[1.0]*15
        s[6+3*4]=2.1
        t=[0.0]*49
        t[6::3]=[2.0]*15
        t[6+3*6]=2.4
        words=[[[s]*40],[[t]*40]]
        left,right=selections(words,0)[39]
        self.assertEqual(left,{-3})
        self.assertEqual(right,{-1})
        with self.assertRaises(AssertionError):
            selections([[[s]*39],[[t]]],0)
