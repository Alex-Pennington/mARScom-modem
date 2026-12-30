# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from agree604ev import accept, CHECKS, FRESH, SEEDS, DW, SELECTED


class TestGate(TestCase):
    def test_full_word(self):
        self.assertTrue(accept(2., 7, [9, 7]))
        self.assertFalse(accept(1e-9, 7, [9, 7]))
        self.assertFalse(accept(2., 7, [9, 7+(1 << 39)]))
        self.assertFalse(accept(2., 7, [7, 7]))

    def test_disjoint(self):
        self.assertEqual(len(set(CHECKS)), 4)
        self.assertTrue(set(CHECKS).isdisjoint(FRESH+SEEDS+DW+SELECTED))
