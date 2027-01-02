# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic trace and pairing checks. No panel executions."""
import unittest

import cw67_hold
import cw68
import cw68_shallow


class RepairTest(unittest.TestCase):
    def test_pairing(self):
        order = list(cw68.roster())
        self.assertEqual(len(order), 40)
        self.assertEqual(len({(n, m) for n, m, _ in order}), 40)
        self.assertFalse({n for n, _, _ in order} & {n for n, _, _ in cw67_hold.roster()})
        self.assertEqual([n for n, m, _ in order if m == 'combined'],
                         [26144905, 26144904, 26145005, 26145004])
        for (_, m, a), (_, other, b) in zip(order[::2], order[1::2]):
            self.assertEqual((m, a), (other, 1-b))

    def test_shallow_is_disjoint_and_counterbalanced(self):
        before = list(cw68.roster())
        after = list(cw68_shallow.roster())
        self.assertEqual(after, [(n+200, m, a) for n, m, a in before])
        self.assertFalse({n for n, _, _ in before} & {n for n, _, _ in after})

    def test_wrong_first(self):
        for words in ((1, 2, 0), (1, 0, 0)):
            self.assertEqual(cw68.repaired(words, 0, 2)['matched_repair'], 1)
            self.assertEqual(cw68.repaired(words, 0, 1)['matched_repair'], 0)

    def test_exact_first_and_tied_passes(self):
        self.assertEqual(cw68.repaired((0, 1, 0), 0, 2)['contested'], 1)
        for words in ((0, 1, 0), (2, 2, 0), (0, 0, 0)):
            self.assertEqual(cw68.repaired(words, 0, 2)['matched_repair'], 0)

    def test_inconsistent_final(self):
        for words in ((1, 0, 1), (-1, 1, 0), (1, 1 << 40, 0)):
            with self.assertRaises(ValueError):
                cw68.repaired(words, 0, 2)


if __name__ == '__main__':
    unittest.main()
