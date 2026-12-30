import unittest
from final603bd import residual


class PartialWord(unittest.TestCase):
    def test_separate_residual_and_prefix(self):
        for m in range(1,5):
            truth = 'ab'*(5+m)
            a = [1,1,1,40+8*m,'ff'+truth[2:]]
            b = [1,1,1,40+8*m,truth[:-2]+'00']
            row = [],truth,[a,b]
            self.assertEqual(residual(row),(m,False,True,True))
            a[-1] = b[-1]
            self.assertEqual(residual(row),(m,True,True,False))
            a[3] -= 8
            self.assertIsNone(residual(row))
            a[3] += 8
            b[2] = 0
            self.assertIsNone(residual(row))
