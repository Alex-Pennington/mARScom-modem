# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from single604ba import grade,np


class Singleton(TestCase):
    def test_agreement_and_coverage(self):
        x = np.array([0,1])
        y = 1-x
        self.assertEqual(grade([(x,x.copy()),(x,y),(y,x),(y,y),(y,y[::-1])],x),
                         ([0,1],[0,2,4],[0],[3]))
        self.assertEqual(grade([],x),([],[],[],[]))
