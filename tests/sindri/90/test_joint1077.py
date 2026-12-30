from itertools import product
import unittest
from joint1077 import joint
from metric916 import encode


class JointPaths(unittest.TestCase):
    def test_brute_force(self):
        for v in ([0]*16,[-7,4,3,-2,1,0,0,-3]*2):
            for i in (0,4,6):
                rows = list(joint(v,i))
                self.assertEqual(len(rows),7-i)
                for n,row in enumerate(rows,i+2):
                    best = {}
                    for bits in product((0,1),repeat=n):
                        pair = ''.join(map(str,bits[i:i+2]))
                        cost = sum(2*a*b for a,b in zip(encode(bits),v[:2*n],strict=True))
                        best[pair] = min(cost,best.get(pair,cost))
                    self.assertEqual(row,best)
