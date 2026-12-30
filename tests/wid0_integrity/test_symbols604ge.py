# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from symbols604ge import matched,soft_bits,compare,rake,np


class SymbolCheck(TestCase):
    def test_direct_and_bit_score_can_reverse(self):
        # Label 01 beats 10 locally despite equal per-bit sum for those labels
        # when 00 and 11 lead. Use a second symbol to break the tie.
        m=np.array([[9.,8.,7.,8.5],[2.,1.75,0.,0.]])
        a,b=compare(m,soft_bits(m),np.array([1,1]),np.array([2,0]))
        self.assertGreater(a.sum(),0)
        self.assertLess(b.sum(),0)

    def test_additive_metrics(self):
        m=np.array([[7.,5.,4.,2.]]*16)
        a,b=compare(m,soft_bits(m),np.repeat(np.arange(4),4),np.tile(np.arange(4),4))
        np.testing.assert_allclose(a*2,b)

    def test_gain_reconstruction(self):
        rng=np.random.default_rng(604)
        z=rng.normal(size=(40,15,4))+1j*rng.normal(size=(40,15,4))
        used=rng.integers(0,2,size=(40,15))
        labels=rng.integers(0,4,size=40)
        m=matched(z,used,labels)
        np.testing.assert_allclose(soft_bits(m).ravel(),rake(z,used,labels),atol=1e-12)
