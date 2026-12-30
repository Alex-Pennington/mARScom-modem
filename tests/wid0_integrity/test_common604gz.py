# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from common604gz import np,separate,components


class CommonFit(TestCase):
    def test_distances_and_swap(self):
        rng=np.random.default_rng(604)
        t,r,gt,gr=rng.normal(size=(4,40,15))+1j*rng.normal(size=(4,40,15))
        mask=rng.integers(0,2,(40,15))
        out=separate(t,r,gt,gr,mask)
        def margin(g):
            return (mask*(abs(r-g)**2-abs(t-g)**2+abs(t)**2-abs(r)**2)).sum(axis=1)
        for actual,g in zip(out[1:4],[gt,gr,(gt+gr)/2]):
            np.testing.assert_allclose(actual,margin(g),atol=1e-10)
        np.testing.assert_allclose(separate(r,t,gr,gt,mask),-out[[0,2,1,3,4]],atol=1e-10)

    def test_refit_on_equal_observations(self):
        t=np.ones((1,1))
        out=separate(t,t,t,0*t,t)
        np.testing.assert_array_equal(out.ravel(),[1,0,0,0,1])

    def test_disjoint_terms(self):
        rng=np.random.default_rng(604)
        z=rng.normal(size=(40,15,4))+1j*rng.normal(size=(40,15,4))
        mask=np.ones((40,15))
        v,same=components('0000000000','0000000001',z,mask)
        self.assertTrue(same.any() and not same.all())
        self.assertGreater(abs(v[4,same]).sum(),0)
        np.testing.assert_allclose(v[0,same],v[4,same],atol=1e-10)
