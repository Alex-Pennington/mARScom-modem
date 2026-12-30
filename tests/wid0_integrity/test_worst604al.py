import unittest
from worst604al import choose


class WorstOmission(unittest.TestCase):
    def test_weak_and_tied(self):
        parts = {1:[2]*4,2:[0,2,2,2],3:[1]*4,4:[1]*4}
        win,m = choose(1,-7,parts,{2:-5,3:-3,4:-3})
        self.assertEqual((win,m),(4,{2:0,3:3,4:3}))
        self.assertEqual(choose(1,-7,{1:parts[1],2:parts[2]},{2:-5})[0],1)

    def test_native_in_list(self):
        win,m = choose(2,0,{2:[.25]*4,4:[0,0,0,1]},{2:0,4:0})
        self.assertEqual(win,2)
        self.assertLess(m[4],0)
