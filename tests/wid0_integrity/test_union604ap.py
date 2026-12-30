# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from best604ap import np,union,digits,best


class FingerPool(unittest.TestCase):
    def test_union(self):
        mask = np.array([[True,False,False],[False,True,False]])
        np.testing.assert_array_equal(union(mask),[[True,True,False]]*2)

    def test_known(self):
        bits = np.arange(40)%3==1
        codes = digits(bits.astype(int)[None])[0]
        soft = 1-2*np.column_stack((codes>>1,codes&1))
        np.testing.assert_array_equal(best(soft.ravel()),bits)

    def test_tied(self):
        with self.assertRaises(AssertionError):
            best(np.zeros(80))
