# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from unused604gs import np,complement,choose,variants


class Unused(TestCase):
    def test_mask(self):
        used=np.random.default_rng(604).integers(0,2,(40,15))
        used[:,7]=1
        masks=variants(used)
        for i in range(1,10):
            other=complement(masks,i)
            self.assertFalse(other[:,7].any())
            np.testing.assert_array_equal(other.astype(int)+np.maximum(masks[i],masks[i+9]),1)
        with self.assertRaises(ValueError):
            complement(masks,10)

    def test_ties(self):
        self.assertEqual(choose({}),set())
        self.assertEqual(choose({'a':-1,'b':-1+1e-9,'c':-2}),{'a','b'})
        self.assertEqual(choose({'a':1,'b':1+1e-5}),{'b'})
        with self.assertRaises(ValueError):
            choose({'a':np.nan})
