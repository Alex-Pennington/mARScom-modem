# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from phase604ho import np,products


class TestPhase(TestCase):
    def test_linear_phase(self):
        rng=np.random.default_rng(604)
        z=np.exp(1j*(np.arange(40)[:,None]*.42+np.arange(4)))
        mask=rng.integers(0,2,z.shape)
        mask[:,0]=1
        np.testing.assert_allclose(products(z*(1+rng.random(z.shape)),mask),
                                   np.exp(1j*.42*np.arange(1,9)),atol=1e-13)

    def test_reference(self):
        rng=np.random.default_rng(405)
        z=rng.normal(size=(40,3))+1j*rng.normal(size=(40,3))
        m=rng.integers(0,2,z.shape)
        out=[]
        for k in range(1,9):
            values=[np.exp(1j*(np.angle(z[j,f])-np.angle(z[j-k,f])))
                    for j in range(k,40) for f in range(3) if m[j,f] and m[j-k,f]]
            out.append(sum(values)/len(values))
        np.testing.assert_allclose(products(z,m),out,atol=1e-13)

    def test_invalid(self):
        z=np.ones((40,1))
        with self.assertRaises(ValueError):
            products(z,z*0)
        with self.assertRaises(ValueError):
            products(z*0,z)

    def test_frozen(self):
        from phase604ho import frozen
        w=frozen()
        self.assertEqual(len(w),8)
        self.assertTrue((w>=0).all())
        self.assertAlmostEqual(w.sum(),1.)
