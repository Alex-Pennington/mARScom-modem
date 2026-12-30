# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from competitor1101 import constrained,path_cost,split


class ForcedMinimum(TestCase):
    def test_ties_across_merged_and_final_states(self):
        for bit in (0,1):
            low,n,w = constrained([0]*18,1,bit)
            self.assertEqual((low,n,(w>>1)&1),(0,256,bit))

    def test_exhaustive(self):
        v = [1,-2,0,5,1,1,9,0,-2,0,-3,4,6,-1,1,3]
        for bit in (0,1):
            d = {w:path_cost(v,w,7) for w in range(256) if (w>>2)&1==bit}
            low,n,w = constrained(v,2,bit)
            self.assertEqual((low,n,d[w]),(min(d.values()),list(d.values()).count(low),low))
            self.assertEqual(sum(x for _,x in split(v,w,0)),low-path_cost(v,0,7))
