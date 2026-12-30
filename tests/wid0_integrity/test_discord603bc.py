import unittest
from discord603bc import split,pack


class MarkerBoundary(unittest.TestCase):
    def test_each_bit(self):
        ref = pack('123456784b',0)
        for j in range(40):
            word = pack(f'{0x123456784b^(1<<j):010x}',0)
            self.assertEqual(split(word,ref),(1,0) if j>=8 else (0,1))
        self.assertEqual(split(ref,ref),(0,0))
