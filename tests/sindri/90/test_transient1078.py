from unittest import TestCase
from transient1078 import excursions


class Adjacent(TestCase):
    def test_every_two_bit_trajectory(self):
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    observed = list(excursions([0,a,b,c],2,1))
                    expect = [(0,a,b)] if a==c and b==3-a else []
                    self.assertEqual(observed,expect)

    def test_final_pair(self):
        self.assertEqual(list(excursions([0,0,0,0,12,0],4,1)),[(2,0,3)])

    def test_missing_last_step(self):
        with self.assertRaises(AssertionError):
            list(excursions([0]*5,4,1))
