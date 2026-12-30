# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from power604hc import BINS,WEIGHTS,np,spectrum


class Power(TestCase):
    def test_known_tones(self):
        t=np.arange(40)
        for k,expected in [(0,40),(2,20),(38,20),(20,40)]:
            x=np.exp(2j*np.pi*t*k/40)[:,None]
            row=spectrum(x)
            np.testing.assert_allclose(row,np.eye(21)[BINS[k]]*expected,atol=1e-9)

    def test_direct_quadratic(self):
        rng=np.random.default_rng(604)
        x=rng.normal(size=(40,15))+1j*rng.normal(size=(40,15))
        x*=rng.integers(0,2,x.shape)
        lag=np.subtract.outer(np.arange(40),np.arange(40))
        direct=[((x@x.conj().T).real*np.cos(2*np.pi*k*lag/40)).sum()/40 for k in range(21)]
        np.testing.assert_allclose(spectrum(x),direct,rtol=0,atol=1e-9)
        self.assertAlmostEqual(spectrum(x)@WEIGHTS['mean'],(abs(x)**2).sum()/40)
        self.assertAlmostEqual(spectrum(x)@WEIGHTS['DC'],(abs(x.sum(axis=0))**2).sum()/40)

    def test_constant_phase_and_sign(self):
        rng=np.random.default_rng(607)
        x=rng.normal(size=(40,3))+1j*rng.normal(size=(40,3))
        np.testing.assert_allclose(spectrum(x),spectrum(1j*x.conj()))
