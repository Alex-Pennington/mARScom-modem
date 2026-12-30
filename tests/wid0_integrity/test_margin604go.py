# SPDX-License-Identifier: GPL-3.0-or-later
from itertools import product
from unittest import TestCase
from margin604go import other,np


class Alternative(TestCase):
    def test_exhaustive(self):
        rng=np.random.default_rng(604)
        for n in (6,7,9):
            scores=rng.normal(size=(n,2))
            values={}
            for b in product((0,1),repeat=n):
                # Compute outputs by cyclic addressing, without state tracking.
                v=0.
                for j in range(n):
                    for k,delays in enumerate([(0,2,3,5,6),(0,1,2,3,6)]):
                        parity=sum(b[(j-x)%n] for x in delays)%2
                        v+=(1-2*parity)*scores[j,k]
                values[b]=v
            for truth in [max(values,key=values.get),min(values,key=values.get),(0,)*n]:
                expected=max(v for b,v in values.items() if b!=truth)
                np.testing.assert_allclose(other(truth,scores),(values[truth],expected),atol=1e-10)

    def test_tie(self):
        self.assertEqual(other([0]*40,np.zeros((40,2))),(0,0))
        with self.assertRaises(ValueError):
            other([1]*5,np.ones((5,2)))
