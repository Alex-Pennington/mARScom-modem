import unittest
from repeat1080 import contributions,np


class Clipping(unittest.TestCase):
    def test_both_limits(self):
        v = np.array([[100]*4,[-100]*4,[2,3,-4,6],[99]*4],dtype=np.int8)
        parts,change,total = contributions(v,np.array([2,-2,2]))
        self.assertEqual(parts,[404,406,392,412])
        self.assertEqual(change,-4*(400-127))
        self.assertEqual(total,4*127+14)
