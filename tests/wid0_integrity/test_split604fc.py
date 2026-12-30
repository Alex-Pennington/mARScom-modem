# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from split604fc import masks


class Finger(TestCase):
    def test_threshold(self):
        s=[0.0]*49
        s[6::3]=[1.0]*15
        s[6]=2.0
        s[48]=3.0
        t=s.copy()
        t[6]=2.001
        t[48]=2.0
        self.assertEqual(masks(s,t),({7},{-7}))
