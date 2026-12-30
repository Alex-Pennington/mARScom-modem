# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
import numpy as np

from halves1045 import contest, contrast


class Contrast(unittest.TestCase):
    def setUp(self):
        self.a = np.array([1.,0,1,0])
        self.b = np.array([0.,1,0,1])

    def test_order_and_scale(self):
        a,b = self.a,self.b
        self.assertEqual(contrast(a,a,b),(1.,1.))
        self.assertEqual(contrast(4*a,b,a),(-1.,-1.))
        self.assertEqual(contest(a,[a,b])[0],0)
        self.assertEqual(contest(a,[b,a])[0],1)

    def test_no_contrast(self):
        a,b = self.a,self.b
        for candidates in ([a],[a,a],[a,a+np.array([0,1,0,0])]):
            self.assertIsNone(contest(a,candidates)[0])

    def test_disagreement(self):
        a,b = self.a,self.b
        y = np.array([1.,0,0,1])
        self.assertEqual(contrast(y,a,b),(1.,-1.))
        self.assertIsNone(contest(y,[a,b])[0])
