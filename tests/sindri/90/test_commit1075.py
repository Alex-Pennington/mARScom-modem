import unittest
from itertools import product
from commit1075 import forced
from metric916 import encode


class ForcedPrefix(unittest.TestCase):
    def test_direct_enumeration(self):
        for v in ([0]*16,[3,-1,-2,5,2,-4,0,0]*2):
            for i in (0,3,7):
                results = list(forced(v,i))
                self.assertEqual(len(results),8-i)
                for j,costs in enumerate(results,i):
                    best = [float('inf')]*2
                    for bits in product((0,1),repeat=j+1):
                        value = sum(2*x*y for x,y in zip(encode(bits),v[:2*j+2],strict=True))
                        best[bits[i]] = min(best[bits[i]],value)
                    self.assertEqual(costs,tuple(best))
