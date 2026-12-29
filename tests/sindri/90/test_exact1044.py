"""Exhaustive independent checks of 1042 tie masks and 1043 penalties."""
from itertools import product
from random import Random
import unittest

import numpy as np
from consensus1042 import step
from metric916 import encode
from penalty1043 import gaps


class ShortPaths(unittest.TestCase):
    def test_paths(self):
        rng = Random(1044)
        for soft in ([0]*20,[rng.randrange(-2,3) for _ in range(20)]):
            paths = {0:(0,0,0,0)}
            for j in range(10):
                paths = step(paths,j,*soft[2*j:2*j+2])
            groups = [[] for _ in range(64)]
            for bits in product(range(2),repeat=10):
                cost = sum(2*a*b for a,b in zip(soft,encode(bits),strict=True))
                word = sum(b<<i for i,b in enumerate(bits))
                groups[word>>4].append((cost,word))
            for b in (0,1):
                forced = gaps(soft,[b]*4,6)
                for state,items in enumerate(groups):
                    best = min(items)[0]
                    tied = [w for c,w in items if c==best]
                    score,rep,lo,hi = paths[state]
                    self.assertEqual(score,best)
                    self.assertIn(rep,tied)
                    self.assertEqual(lo,np.bitwise_and.reduce(tied))
                    self.assertEqual(hi,np.bitwise_or.reduce(tied))
                    other = min(c for c,w in items if (w>>3)&1!=b)
                    self.assertEqual(forced[3,state],other-best)


if __name__=='__main__':
    unittest.main()
