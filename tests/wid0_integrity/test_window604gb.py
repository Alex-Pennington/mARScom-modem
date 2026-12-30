# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from window604gb import np,h,outside,without,contributions,metrics


class Window(TestCase):
    def test_edges_have_no_support_for_fit_only(self):
        weights=h.weights()
        for group,missing in [(0,[0,1,2]),(3,[37,38,39])]:
            keep=outside(group)
            self.assertEqual(np.flatnonzero(weights[:,keep].sum(axis=1)==0).tolist(),missing)
            with self.assertRaises(ValueError):
                without(weights,keep)
            self.assertEqual(without(weights[keep],keep).shape,(30,40))

    def test_interior_weights(self):
        w=h.weights()
        index=np.arange(40)
        for group in (1,2):
            keep=outside(group)
            weights=without(w,keep)
            self.assertTrue(np.all(weights[:,~keep]==0))
            self.assertTrue(np.all(weights[index[:,None]%4==index%4]==0))
            np.testing.assert_allclose(weights.sum(axis=1),1)
            self.assertTrue(np.allclose(weights[keep],without(w[keep],keep)))

    def test_rows_and_pairing(self):
        rng=np.random.default_rng(604)
        z=rng.normal(size=(3,40,15))+1j*rng.normal(size=(3,40,15))
        keep=outside(1)
        w=without(h.weights(),keep)
        used=rng.integers(0,2,size=(40,15))
        x=contributions(z,w[keep],used,keep)
        g=w@z
        direct=(used*(abs(z)**2-abs(z-g)**2)).sum(axis=-1)[:,keep]
        np.testing.assert_allclose(x,direct,atol=1e-10)
        np.testing.assert_array_equal(metrics(np.array([5,6,4,5])),[0,-1,1])
        with self.assertRaises(ValueError):
            metrics(np.array([1,np.nan]))
