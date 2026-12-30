# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from pool604gf import np,grade,scores,soft_bits
from symbols604ge import compare


class Pool(TestCase):
    def test_direct_pair_consistency(self):
        rng=np.random.default_rng(604)
        m=rng.normal(size=(40,4))
        labels=rng.integers(0,4,size=(11,40))
        sym,bit=scores(labels,m)
        for i in range(10):
            a,b=compare(m,soft_bits(m),labels[-1],labels[i])
            self.assertAlmostEqual(sym[-1]-sym[i],a.sum())
            self.assertAlmostEqual(bit[-1]-bit[i],b.sum())

    def test_reference_last(self):
        self.assertEqual(grade(np.array([4,3,2,3])),(1,1,-1))
        self.assertEqual(grade(np.array([2,1,3])),(0,0,1))
        self.assertEqual(grade(np.array([3,3])),(0,1,0))
