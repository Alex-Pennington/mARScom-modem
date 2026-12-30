# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from held604ft import weights, labels, score, np


class CrossFit(TestCase):
    def test_no_leakage(self):
        w=weights()
        np.testing.assert_allclose(w.sum(axis=1),1.)
        for i in range(40):
            allowed=[j for j in range(40) if abs(i-j)<=8 and j%4!=i%4]
            self.assertEqual(np.flatnonzero(w[i]).tolist(),allowed)
        self.assertAlmostEqual(w[16,15]/w[16,13],8/6)

    def test_exact_match_and_mask(self):
        word='12abc456de'
        corr=np.zeros((40,15,4),complex)
        corr[np.arange(40),:,labels(word)]=3+4j
        used=np.zeros((40,15))
        used[:,7]=1
        np.testing.assert_allclose(score(word,corr,used),[250.]*4)
        self.assertLess(score('12abc456df',corr,used).sum(),1000.)

    def test_only_one_fold_present(self):
        corr=np.zeros((40,15,4),complex)
        corr[::4,:,:]=1
        margins=score('0000000000',corr,np.ones((40,15)))
        self.assertEqual(margins[0],0)
        self.assertTrue((margins[1:]<0).all())
