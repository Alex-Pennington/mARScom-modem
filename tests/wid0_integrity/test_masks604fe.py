# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from masks604fe import bank, sets
from exposure604fe import changes


class Selection(TestCase):
    def test_binary_order(self):
        raw = bank([({-7, 7}, {-2}), (set(), {1})])
        self.assertEqual(len(raw), 60)
        self.assertEqual([i for i, v in enumerate(raw) if v], [0, 14, 20, 53])

    def test_final_energy_reads_following_entry(self):
        s = [0.0]*49
        s[6::3] = [1.0]*15
        t = s.copy()
        t[21] = 3.0
        a = sets([None, None, [[s]*40], [[s]]])
        b = sets([None, None, [[s]*40], [[t]]])
        self.assertEqual(b[-1], (set(), {-2}))
        self.assertEqual(changes(a, b), [[], [39]])
