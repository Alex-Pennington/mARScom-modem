# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from itertools import combinations
from joint604bn import np, feasible


def valid(mask, base, parts):
    same = mask[:, None] == mask[None, :]
    return (base+(parts*same[:, None, :]).sum(2)).max() <= 1e-8


class TestJoint(unittest.TestCase):
    def test_compare_enumeration(self):
        rng = np.random.default_rng(604)
        results = set()
        for n in (4, 8, 10):
            for r in (1, 2, 3):
                d = abs(np.arange(n)[:, None]-np.arange(n))
                for shift in (-6, -3, 0, 4):
                    base = rng.integers(-3, 4, size=(n, 3))+shift
                    parts = rng.integers(-4, 5, size=(n, 3, n))
                    parts *= ((d > 0) & (d <= r))[:, None, :]
                    expect = any(valid(np.isin(np.arange(n), subset), base, parts)
                                 for subset in combinations(range(n), n//2))
                    actual = feasible(base, parts, r)
                    results.add(expect)
                    self.assertEqual(actual is not None, expect)
                    if expect:
                        self.assertTrue(valid(actual, base, parts))
        self.assertEqual(results, {True, False})

    def test_balance_and_edges(self):
        # Requiring every adjacent pair together is impossible at half weight.
        n = 40
        base = np.ones((n, 1))
        parts = np.zeros((n, 1, n))
        base[-1] = 0
        for i in range(n-1):
            parts[i, 0, i+1] = -2
        self.assertIsNone(feasible(base, parts, 1))
        base[19] = 0
        self.assertTrue(valid(feasible(base, parts, 1), base, parts))
