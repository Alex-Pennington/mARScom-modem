# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from labels604ao import np,rescore
from stop603bp import unpack,pack


class Training(unittest.TestCase):
    def test_excludes_self_and_masks(self):
        corr = np.zeros((40,2,4),complex)
        corr[:,0,0] = 1j
        corr[:,1,3] = 2
        used = np.ones((40,2),bool)
        used[:,1] = False
        labels = np.zeros(40,int)
        np.testing.assert_array_equal(rescore(corr,used,labels),np.ones(80))
        labels[12] = 3
        x = rescore(corr,used,labels).reshape(40,2)
        np.testing.assert_array_equal(x[[3,12,21]],np.ones((3,2)))
        np.testing.assert_allclose(x[11],[1-8/72]*2)
        used[11,1] = True
        np.testing.assert_allclose(rescore(corr,used,labels)[22:24],[1-40/72]*2)

    def test_pack(self):
        for i in range(40):
            data = f'{1<<i:010x}'
            self.assertEqual(unpack(pack(data,0)),f'{1<<i:040b}')
