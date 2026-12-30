import unittest
from quarters604ak import contrast


class Quarters(unittest.TestCase):
    def test_flip_and_tie(self):
        self.assertEqual(contrast([3,1,1,0],[0,2,1,1],1),
                         ([3,-1,0,-1],[-2,2,1,2]))
        self.assertEqual(contrast([1,0,0,0],[0]*4,1)[1][0],0)

    def test_wrong_total(self):
        with self.assertRaises(AssertionError):
            contrast([0]*4,[0]*4,1)
