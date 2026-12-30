import unittest
from itertools import product
from random import Random
from join1058 import bound
from dispute1055 import disputed
from single1056 import sites,runs
from segment1057 import segments


class Join(unittest.TestCase):
    def test_exhaustive(self):
        rng = Random(1058)
        for n in (4,7,10,12):
            def bits():
                return tuple(rng.randrange(2) for _ in range(n))
            truth = bits()
            words = [bits() for _ in range(8)]
            valid = [p for p in product((0,1),repeat=n)
                     if all(any(p[max(0,j-6):j+1]==w[max(0,j-6):j+1] for w in words)
                            for j in range(n))]
            best = min(sum(a!=b for a,b in zip(p,truth)) for p in valid)
            self.assertEqual(bound(truth,words+words)[:2],(best,len(valid)))

    def test_rejoin(self):
        zero = [0]*8
        result = bound(zero,[[1]+[0]*7,[0]*7+[1]])
        self.assertEqual(result,(0,4,[]))
        self.assertEqual(bound(zero,[[1]+[0]*7]),(1,1,list(range(7))))

    def test_boundaries(self):
        words = [bytes(2),bytes([129,1])]
        self.assertEqual(sites(words),[0,7,8])
        self.assertEqual(disputed(words),[7])
        self.assertEqual(runs(sites(words)),[[0],[7,8]])
        self.assertEqual(segments(words[0],words),[(0,),(7,8)])
        self.assertEqual(segments(bytes(1),[bytes([65])]),[(0,6)])
