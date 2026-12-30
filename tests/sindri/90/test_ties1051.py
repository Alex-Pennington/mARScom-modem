from itertools import product
import unittest
from ties1051 import complete, metric


class Cutoff(unittest.TestCase):
    def test_against_exhaustive(self):
        for v in ([0]*10,[1,-3,4,2]*4,list(range(-7,7))):
            full = sorted((metric(b,v),b) for b in product((0,1),repeat=len(v)//2))
            expected = {b for c,b in full if c<=full[2][0]}
            counts,paths = complete(v)
            self.assertEqual(counts.total(),len(expected))
            self.assertEqual(set(map(tuple,paths)),expected)

    def test_over_budget(self):
        counts,paths = complete([0]*12)
        self.assertEqual(counts.total(),64)
        self.assertIsNone(paths)
