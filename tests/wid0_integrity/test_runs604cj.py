# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from itertools import product

from runs604cj import np, cover, diverse, minimum_prefix


class TestCoverage(unittest.TestCase):
    def test_every_source_assignment(self):
        rng = np.random.default_rng(60433)
        for n in range(3, 8):
            t, *ids = rng.choice(1 << n, size=4, replace=False).tolist()
            stuck, losses = cover(ids, t, n)
            brute = [n]*n
            for labels in product(range(3), repeat=n):
                runs = max(1, sum(x != labels[i-1] for i, x in enumerate(labels)))
                loss = sum(((t^ids[x]) >> i) & 1 for i, x in enumerate(labels))
                brute[runs-1] = min(brute[runs-1], loss)
            brute = np.minimum.accumulate(brute).tolist()
            self.assertEqual(losses+[losses[-1]]*(n-len(losses)), brute)
            self.assertEqual(len(stuck), brute[-1])

    def test_wrap_and_prefix(self):
        ids = np.array([0xff, 0xff00, 0xffff0000])
        self.assertEqual(minimum_prefix(ids, 0), 2)
        self.assertEqual(minimum_prefix(ids, (1<<32)-1), 3)
        self.assertIsNone(minimum_prefix(ids, (1<<40)-1))

    def test_distance_order(self):
        self.assertEqual(diverse(np.array([0, 1, 2, 7]), 3), [0, 7, 1])
