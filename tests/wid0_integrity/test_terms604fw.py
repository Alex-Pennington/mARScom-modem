# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from terms604fw import np, terms, components, h


class Decomposition(TestCase):
    def test_constant_gain(self):
        z=np.full((40,15,4),3+4j)
        mask=np.zeros((40,15))
        mask[:,7]=1
        fit,pen=terms('0000000000',z,mask)
        np.testing.assert_allclose(fit,50*mask)
        np.testing.assert_allclose(pen,25*mask)

    def test_reconstruction(self):
        rng=np.random.default_rng(604)
        z=rng.normal(size=(40,15,4))+1j*rng.normal(size=(40,15,4))
        mask=rng.random((40,15))>.5
        mask[:,7]=True
        word='1029384756'
        scores=h.score(word,z,mask)
        record=(word,[],{},z,mask)
        parts=components(record,{word:scores.sum()})[word]
        np.testing.assert_allclose(parts.sum(axis=1),scores,atol=1e-10)
        with self.assertRaises(AssertionError):
            components(record,{word:scores.sum()+1})
