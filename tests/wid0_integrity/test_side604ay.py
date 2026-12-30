# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from side604ay import np,one_side,rescore


class Side(TestCase):
    def test_direction_and_normalization(self):
        used = np.ones((40,1),bool)
        labels = np.zeros(40,int)
        corr = np.zeros((40,1,4),complex)
        corr[:,0,0] = 1+1j
        for side in (-1,0,1):
            a = one_side(corr,used,labels,side).reshape(40,2)
            expected = np.full((40,2),2.)
            if side:
                expected[0 if side<0 else -1] = 0
            np.testing.assert_array_equal(a,expected)
        corr[21,0,0] = 101+101j
        left = one_side(corr,used,labels,-1).reshape(40,2)
        right = one_side(corr,used,labels,1).reshape(40,2)
        self.assertEqual(left[20,0],2.)
        self.assertEqual(right[22,0],2.)
        self.assertGreater(right[20,0],2.)
        self.assertGreater(left[22,0],2.)
        self.assertEqual(left[30,0],2.)
        np.testing.assert_array_equal(one_side(corr,used,labels,0),rescore(corr,used,labels))
