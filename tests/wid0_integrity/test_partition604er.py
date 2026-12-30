# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from partition604er import errors, regions, np


class TestNoiseRegions(TestCase):
    def test_bounds(self):
        r = regions(1024, 48000, 20)
        self.assertEqual(r[1024+2*5120-1], 4)
        self.assertEqual(r[1024+2*5120], 1)
        self.assertEqual(r[1024+3*5120], 4)
        self.assertEqual(r[1024+6*5120], 4)
        self.assertEqual(r[1024+6*5120+1], 2)
        self.assertEqual(r[1024+7*5120+1], 4)
        self.assertEqual(np.count_nonzero(r != 4), 10240)

    def test_end_and_tail(self):
        r = '0'*12
        arm = [1, 1, 1, 48, 2, 'f'+'0'*10+'3']
        self.assertEqual(errors(r, arm), [4, 2])
        arm[3] = 40
        self.assertIsNone(errors(r, arm))
