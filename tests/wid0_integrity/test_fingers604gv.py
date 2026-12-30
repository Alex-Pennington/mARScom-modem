# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from fingers604gv import grid,np,OFFSETS,masks


class OffsetGrid(TestCase):
    def test_all_combinations(self):
        used=np.zeros((40,15))
        used[:,7]=1
        a=grid(used)
        self.assertEqual(len(np.unique(a,axis=0)),512)
        full=masks(used)[-1]
        for n,mask in enumerate(a):
            self.assertEqual(set(np.flatnonzero(mask[16]-used[16])-7),
                             {o for k,o in enumerate(OFFSETS) if n>>k&1})
            for bit,site in [(7,19),(8,22)]:
                np.testing.assert_array_equal(mask[site],(full if n>>bit&1 else used)[site])
        np.testing.assert_array_equal(a[-1],full)

    def test_preserve_original(self):
        used=np.random.default_rng(604).integers(0,2,(40,15))
        used[:,7]=1
        self.assertTrue((grid(used)>=used).all())
