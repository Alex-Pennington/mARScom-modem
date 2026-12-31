# SPDX-License-Identifier: GPL-3.0-or-later
import math
import unittest
import numpy as np

import credit1102q as q
from tail1102q import odds, retain, LIMIT


class Credit(unittest.TestCase):
    def test_complete_enumeration(self):
        # Independent direct convolution for all 65536 two-byte differences.
        nums = np.arange(65536)
        bits = (nums[:, None] >> np.arange(16)) & 1
        rng = np.random.default_rng(9982)
        weights = rng.uniform(-6, 6, (16, 2))
        cost = np.zeros(len(nums))
        for gen, poly in enumerate((91, 121)):
            out = np.zeros_like(bits)
            for tap in range(7):
                if (64 >> tap) & poly:
                    out[:, tap:] ^= bits[:, :16-tap]
            cost += out @ weights[:, gen]
        agree = nums % 256 == 0
        expected = math.log(np.exp(-cost[~agree]).sum()/np.exp(-cost[agree]).sum())
        self.assertAlmostEqual(odds(weights)[0], expected, places=10)

    def test_suffix_ambiguity(self):
        # No information on the last byte. An error there alone must not
        # reduce credit, and absent evidence everywhere must not earn trust.
        self.assertEqual(retain(odds([(10,10)]*40+[(0,0)]*8)), 359)
        for k, x in enumerate(odds([(0,0)]*48), 1):
            self.assertAlmostEqual(x, math.log(256**k-1))
        self.assertEqual(retain([0, 0, 0, LIMIT, LIMIT+1]), 357)
        for bad in [[], [1]*4, [math.nan]*5]:
            with self.assertRaises(ValueError):
                retain(bad)
        for bad in [[], [(1,2)]*49, [(1,math.inf)]*48, [(11,0)]*48]:
            with self.assertRaises(ValueError):
                odds(bad)

    def test_localization(self):
        for d in (6,8,9,12,16,20,25):
            state = 0
            cost = []
            for i in range(q.m.BITS-48, q.m.BITS):
                reg = state + 64*(i in q.m.event(d)[1])
                cost.append([10*(-1)**((reg & p).bit_count() % 2) for p in (91,121)])
                state = reg >> 1
            self.assertEqual(retain(odds(cost)), min(359, (q.m.BITS-d)//8))

    def test_suffix_relabeling(self):
        # Changing the claimed last byte permutes the same set of endings
        # in both sums. Check all 256 labels, including the omitted costs.
        signs = np.random.default_rng(902).uniform(-10, 10, 96)
        signs[[2, 49, 56]] = 0
        expected = odds(signs.reshape(48, 2))
        for suffix in range(256):
            costs = signs.copy()
            reg = 0
            for i in range(8):
                reg = (reg >> 1) | (((suffix >> i) & 1) << 6)
                for j, poly in enumerate((91, 121)):
                    if (reg & poly).bit_count() % 2:
                        costs[80+2*i+j] *= -1
            got = odds(costs.reshape(48, 2))
            np.testing.assert_allclose(got, expected, atol=1e-10, rtol=0)
            self.assertEqual(retain(got), retain(expected))

    def test_pairing(self):
        seed = q.BASE[0]
        rows = [dict(seed=seed, distance=d, side=side, order='10' if j%2 else '01',
                     wave=('b' if side == 'full' else 'a')*64, stock=q.TARGET,
                     trial=q.TARGET, scores=[-20]*5, cpu=[1, 2], rss=3)
                for j, (side, d) in enumerate(q.CASES)]
        rows[5].update(trial=(q.OPEN,358,False), scores=[-20]*4+[25])
        g = q.audit(rows, [seed])[seed, 'clip']
        self.assertEqual((g['bad0'],g['bad1'],g['good_bytes_lost']), (5,4,0))
        for bad in [rows[:-1],rows+[rows[0]],rows[::-1]]:
            with self.assertRaises(ValueError):
                q.audit(bad, [seed])
        for bad in [dict(order='10'), dict(wave='b'*64), dict(cpu=[0,2]),
                    dict(trial=(q.OPEN,358,False)), dict(scores=[20]*5)]:
            with self.assertRaises(ValueError):
                q.audit([dict(rows[0],**bad),*rows[1:]], [seed])
