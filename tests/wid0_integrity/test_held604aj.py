import unittest
from held604aj import decision


class PredictionCheck(unittest.TestCase):
    def test_strict_prediction_and_fit(self):
        for fit,cv,expected in [(2,3,5),(2,2,7),(0,4,7),(1,4,7)]:
            rival,gap,take = decision((1,7),2,{5:fit,3:-1},{5:cv,3:8})
            self.assertEqual((rival,gap,take),((fit,5),cv-2,expected))

    def test_duplicate_and_nonfinite(self):
        for value in (4,float('nan')):
            with self.assertRaises(AssertionError):
                decision((1,7),2,{7:1},{7:value})
