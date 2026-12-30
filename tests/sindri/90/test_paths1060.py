from itertools import product
from random import Random
from unittest import TestCase
from paths1060 import paths,winner


class Paths(TestCase):
    def test_enumeration(self):
        rng = Random(1060)
        for n in (4,7,8,11):
            donors = [tuple(rng.randrange(2) for _ in range(n)) for _ in range(12)]
            expected = {sum(b<<j for j,b in enumerate(p)) for p in product((0,1),repeat=n)
                        if all(any(w[max(0,j-6):j+1]==p[max(0,j-6):j+1] for w in donors)
                               for j in range(n))}
            count,actual = paths(donors)
            self.assertEqual(set(actual),expected)
            self.assertEqual(count,len(expected))
            self.assertEqual(paths(donors,count-1),(count,None))

    def test_strict_winner(self):
        self.assertIsNone(winner(1,lambda i,j:True))
        for outcomes in product((-1,0,1),repeat=6):
            pairs = [(i,j) for i in range(4) for j in range(i)]
            edges = {(i,j) if v==1 else (j,i) for (i,j),v in zip(pairs,outcomes) if v}
            expected = next((i for i in range(4) if all(i==j or (i,j) in edges
                                                        for j in range(4))),None)
            self.assertEqual(winner(4,lambda i,j:(i,j) in edges),expected)
