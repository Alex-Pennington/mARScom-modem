# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from separate604es import changes, SELECTED, FRESH, SEEDS, DW


class TestSeparate(TestCase):
    def test_disjoint(self):
        self.assertEqual(len(set(SELECTED)), 4)
        self.assertTrue(set(SELECTED).isdisjoint(FRESH+SEEDS+DW))

    def test_new_wrong_bits(self):
        ref = '0'*72
        original = '0'*60+'f'+'0'*11
        current = '0'*60+'8'+'0'*9+'01'
        arm = [1, 1, 1, 288, 8, current]
        self.assertEqual(changes(ref, original, arm), (1, 1, 1))
        arm[2] = 0
        self.assertIsNone(changes(ref, original, arm))
