"""Small synthetic controls for held, fixed-path and delay diagnostics."""
from random import Random
import unittest

import numpy as np

from free1038 import compare
from influence1036 import bounds
from settle1039 import delays, observe, winners


class Controls(unittest.TestCase):
    def test_reversals(self):
        # Lag 1. Bit 0 differs at emission. Bit 1 differs only later.
        # Bit 2 first differs before emission and must not be counted.
        h = [0,1,4,2,0]
        self.assertEqual(delays(h,3,1).tolist(),[2,3,0])
        with self.assertRaises(ValueError):
            delays(h[:3],3,1)

    def test_history(self):
        rng = Random(1039)
        for soft in ([0]*156,[rng.randrange(-5,6) for _ in range(48)]+[100]*108):
            h = winners(soft)
            n = 44
            early,end,_ = observe(soft,n)
            self.assertEqual(early,[(h[i+34]>>i)&1 for i in range(n)])
            self.assertEqual(end,[(h[-1]>>i)&1 for i in range(n)])
            self.assertEqual(delays(h,n,34).tolist(),
                [max([j-i+1 for j in range(i+34,len(h)) if ((h[j]>>i)&1)!=end[i]],
                     default=0) for i in range(n)])

    def test_deletion(self):
        t = np.array([[1,5,-4],[0,-1,1]])
        self.assertEqual(bounds(t).tolist(),[[2,-3,6],[0,-1,1]])
        self.assertFalse(bounds(t[:,:0]).any())

    def test_boundary(self):
        ref = [0]*1920
        soft = np.ones(3840,dtype=int)
        x = ref.copy()
        x[0] = 1
        self.assertEqual(compare(x,ref,soft),(1,0,0,20))
        x[-1] = 1
        with self.assertRaises(ValueError):
            compare(x,ref,soft)


if __name__=='__main__':
    unittest.main()
