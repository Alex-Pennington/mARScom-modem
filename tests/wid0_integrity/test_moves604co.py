# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from itertools import permutations

from moves604co import reach, parse, np


class TestMoves(unittest.TestCase):
    def test_two_bit_bridge(self):
        q = {0: 1., 1: 0., 2: 1., 3: 2.}
        self.assertEqual(reach(q, 0, 3, 1), (None, 2))
        self.assertEqual(reach(q, 0, 3, 2), (1, 0))

    def test_all_orders(self):
        rng = np.random.default_rng(60439)
        for _ in range(20):
            q = dict(enumerate(rng.integers(0, 10, 16)))
            for width in (1, 2):
                paths = []
                for order in permutations([1, 2, 4, 8]):
                    for cuts in range(8):
                        edits = [order[0]]
                        for i, v in enumerate(order[1:]):
                            if cuts >> i & 1:
                                edits.append(v)
                            else:
                                edits[-1] |= v
                        if max(e.bit_count() for e in edits) > width:
                            continue
                        word = 5
                        for edit in edits:
                            if q[word^edit] <= q[word]:
                                break
                            word ^= edit
                        if word == 10:
                            paths.append(len(edits))
                self.assertEqual(reach(q, 5, 10, width)[0], min(paths, default=None))

    def test_parse(self):
        self.assertEqual(parse(['5', '0x1.8p+1']), {5: 3.})
        with self.assertRaises(AssertionError):
            parse(['7', '0x1p0', '7', '0x2p0'])

    def test_barrier(self):
        from barrier604co import limits
        q = {w: -w.bit_count() for w in range(8)}
        q[7] = 1
        radius, drop = limits(q, 0, 7)
        self.assertEqual((radius[0], drop[0]), (3, 1))
        q[1] = .25
        radius, drop = limits(q, 0, 7)
        self.assertEqual((radius[0], drop[0]), (2, 0))
