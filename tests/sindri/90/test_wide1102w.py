# SPDX-License-Identifier: GPL-3.0-or-later
import math
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

import wide1102w as w


class Wide(unittest.TestCase):
    def test_costs(self):
        rng = np.random.default_rng(1782)
        deltas = rng.uniform(-10, 10, (4, 3, 680))
        actual = w.scores(deltas)
        self.assertEqual(actual.shape, (4, 4263))
        self.assertEqual(len(set(w.PAIRS)), 4263)
        for i, pair in enumerate(w.PAIRS):
            a, b = pair
            self.assertTrue(0 <= a < b < 714 and b-a <= 6)
            expected = sum(deltas[:, m-1, j] for j, m in w.s.combined(pair) if j < 680)
            np.testing.assert_allclose(actual[:, i], expected, atol=1e-10, rtol=0)
        deltas[0, 0, 0] = np.nan
        with self.assertRaises(ValueError):
            w.scores(deltas)

    def test_against_scalar_search(self):
        rng = np.random.default_rng(350)
        gray = np.array([0, 2, 6, 4])
        rc = SimpleNamespace(PSK8=np.exp(1j*np.pi/4*np.arange(8)),
                             SCR=rng.integers(0, 8, size=160), GRAY={'1200': gray})
        phase = np.tile(rc.SCR, 36).reshape(144, 40)
        labels = rng.integers(0, 4, size=(144, 20))
        phase[:, :20] = (phase[:, :20]+gray[labels]) % 8
        events = {bits: [(j, m) for j, m in w.s.combined(bits) if j < 680] for bits in w.PAIRS}
        for b, bits in enumerate([(0, 3), (342, 345), (707, 713), (27, 28)]):
            y = rc.PSK8[phase] * (.94-.21j)
            y += .30*(rng.normal(size=y.shape)+1j*rng.normal(size=y.shape))
            for j, mask in events[bits]:
                f, k = 36*b+j//20, j % 20
                i = labels[f, k]
                y[f, k] *= rc.PSK8[(gray[i ^ mask]-gray[i]) % 8]
            obs = dict(r=y, tsym=phase)
            with patch.object(w.s, 'PAIRS', events):
                expected = w.s.pair_peak(rc, obs)
            got = w.peak(rc, obs)
            self.assertAlmostEqual(got[0], expected[0], places=9)
            self.assertEqual(got[1:], expected[1:])
            self.assertEqual(w.veto(w.s.BASE, got), w.s.ABSTAIN)
            for j in range(4):
                y[36*j+34:36*j+36] = 1e6
            self.assertEqual(got, w.peak(rc, obs))

    def test_refusal_and_threshold(self):
        self.assertAlmostEqual(w.LIMIT, math.log(17052/1e-6))
        a = (w.LIMIT, 3, (3, 6))
        for old in (w.s.ABSTAIN, (w.q.OPEN, 269, False), (w.q.WRONG, 0, False)):
            self.assertEqual(w.veto(old, None), old)
            with self.assertRaises(ValueError):
                w.veto(old, a)
        self.assertEqual(w.veto(w.s.BASE, a), w.s.ABSTAIN)
        self.assertEqual(w.veto(w.s.BASE, (w.LIMIT-1e-8, *a[1:])), w.s.BASE)
        for bad in ((math.nan, *a[1:]), (w.LIMIT, 4, a[2]), (w.LIMIT, 0, (1, 8)), None):
            with self.assertRaises(ValueError):
                w.veto(w.s.BASE, bad)

    def test_roster(self):
        self.assertEqual(sum(map(len, w.ROSTER.values())), 18)
        self.assertEqual(len(set(w.GROUPS[0]) | set(w.GROUPS[1])), 8)
        for cases in w.ROSTER.values():
            self.assertEqual(cases[0], w.s.TRUE)
            self.assertEqual(len(cases), len(set(cases)))
        for k in ('loss', 'lost_bytes', 'new_wrong', 'clean_fail'):
            self.assertFalse(w.safe(w.Counter({k: 1})))
