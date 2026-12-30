import unittest
from agree604am import rank


class Agreement(unittest.TestCase):
    def test_unique(self):
        self.assertEqual(rank(8,-3,{8:[1]*4,3:[0]*4},{3:1},3),
                         (3,[1]*4,1,[1]*4))

    def test_tied_omission(self):
        self.assertEqual(rank(8,-3,{8:[1]*4,3:[0,1,1,1]},{3:-2},8),
                         (8,[2,1,1,1],2,[1,2,2,2]))

    def test_split(self):
        self.assertEqual(rank(8,-3,{8:[1]*4,3:[0,1,1,2]},{3:-3},3),
                         (8,[1,2,2,1],2,[2,1,1,1]))
