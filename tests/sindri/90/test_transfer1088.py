import unittest
from transfer1088 import switches


class Released(unittest.TestCase):
    def test_cutoff_and_count(self):
        self.assertEqual(list(switches([0,3,12],3,0,4,0)),[(2,2,0,0)])
        self.assertEqual(list(switches([0,3,12],3,0,4,1)),[])
        self.assertEqual(list(switches([0,0,3,4],3,0,4,0)),[(3,2,1,1)])
        self.assertEqual(list(switches([0,0,3,4],1,0,4,0)),[])
