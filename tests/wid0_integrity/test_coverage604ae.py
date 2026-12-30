import unittest
from coverage604ae import distances
from shared604ad import word
from clean603be import distances as split
from truth603q import pack


class RecoveryCoverage(unittest.TestCase):
    def test_only_top_eight_expand(self):
        for bits in [0,1,2,3,7,18,40]:
            candidate = (1<<bits)-1
            far = (1<<40)-1
            self.assertEqual(distances(0,[far]*7+[candidate]),(bits,bits,max(0,bits-2)))
            self.assertEqual(distances(0,[far]*8+[candidate]),(bits,40,min(bits,38)))

    def test_partial_payload(self):
        for n in range(6):
            data = '12'*5+'34'*n
            ref,mask = word(data,1)
            self.assertEqual(mask.bit_count(),8*n)
            self.assertEqual(ref,mask&pack('34'*5,0))
            self.assertEqual(split([0,ref^mask,ref,ref^(mask^((1<<40)-1)),ref],n),
                             [(n*8,0),(0,0),(0,40-n*8)])
