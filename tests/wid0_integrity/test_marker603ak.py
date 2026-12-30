# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from marker603ak import errors,pack
from byte603am import rank
from decoy603an import best


class MarkerDiagnostic(TestCase):
    def test_partition(self):
        ref = pack('a54b65a5b2',0)
        for i in range(40):
            altered = int('a54b65a5b2',16) ^ (1 << i)
            self.assertEqual(errors(pack(f'{altered:010x}',0),ref),
                             (1,0) if i>=32 else (0,1))
        self.assertEqual(errors(ref^((1<<40)-1),ref),(8,32))

    def test_rank_and_tie(self):
        values = [-1.0]*256
        values[255] = 0.5
        self.assertEqual(rank(values,255),(0,0,1.5))
        self.assertEqual(best(values),(255,0.5,1.5))
        values[17] = 0.5
        self.assertEqual(rank(values,255),(0,1,0.0))
        self.assertEqual(best(values)[2],0.0)
        values[10] = 0.75
        self.assertEqual(rank(values,17),(1,1,-0.25))
        for invalid in [float('nan'),float('inf')]:
            values[0] = invalid
            with self.assertRaises(AssertionError):
                best(values)
            with self.assertRaises(AssertionError):
                rank(values,0)
