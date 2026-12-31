# SPDX-License-Identifier: GPL-3.0-or-later
from copy import deepcopy
import unittest

import numpy as np

import probe1102t as t


def example():
    w = dict(fit=True, consistent=True, supported=True, power=.996, far_p=0, far_d=0)
    good = dict(whole=t.s.BASE, raw=t.s.BASE, windows=[w.copy() for _ in range(4)], last='real')
    bad = deepcopy(good)
    bad.update(whole=t.s.ABSTAIN, raw=t.s.ABSTAIN)
    bad['windows'][0].update(power=.984, supported=False)
    return bad, good


class TestScale(unittest.TestCase):
    def test_neighbors(self):
        rng = np.random.default_rng(44112)
        z = rng.normal(size=(34, 20)) + 1j*rng.normal(size=(34, 20))
        obs = t.neighbor_noise(z)
        for k in range(34):
            noise = []
            for f, row in enumerate(z):
                if 1 <= abs(k-f) <= 2:
                    noise.extend(abs(row-sum(row)/len(row))**2)
            self.assertAlmostEqual(obs[k], np.median(noise)*20/19/np.log(2))
            other = z.copy()
            other[k] *= 100
            self.assertEqual(t.neighbor_noise(other)[k], obs[k])
        np.testing.assert_allclose(obs, t.neighbor_noise(z + np.arange(34)[:, None]))

    def test_invalid(self):
        for z in (np.ones((36, 20)), np.zeros((34, 19)), np.full((34, 20), np.nan)):
            with self.assertRaises(ValueError):
                t.neighbor_noise(z)

    def test_roster(self):
        t.verify_cases()
        seeds = {seed for g in t.GROUPS for seed in g}
        self.assertEqual(len(seeds), 14)
        self.assertEqual(sum(len(t.roster(seed)) for seed in seeds), 98)
        with self.assertRaises(ValueError):
            t.roster(11034009)


class TestDecision(unittest.TestCase):
    def test_only_power(self):
        old, new = example()
        self.assertEqual(t.choose(old, new), t.s.BASE)
        for key in ('fit', 'consistent', 'supported'):
            for k in range(4):
                for index in (0, 1):
                    if (index, k, key) == (0, 0, 'supported'):
                        continue
                    arms = example()
                    arms[index]['windows'][k][key] = False
                    self.assertEqual(t.choose(*arms), t.s.ABSTAIN)

    def test_refusals(self):
        for key in ('far_p', 'far_d'):
            old, new = example()
            old['windows'][0][key] = 1
            self.assertEqual(t.choose(old, new), t.s.ABSTAIN)
        for index in (0, 1):
            arms = example()
            arms[index]['last'] = 'NOT VERIFIABLE'
            self.assertEqual(t.choose(*arms), t.s.ABSTAIN)
        old, new = example()
        new['windows'][0]['power'] = .989999
        self.assertEqual(t.choose(old, new), t.s.ABSTAIN)
        old, new = example()
        new['whole'] = t.s.ABSTAIN
        self.assertEqual(t.choose(old, new), t.s.ABSTAIN)

    def test_preserve(self):
        for prior in (t.s.BASE, (t.q.WRONG, 0, False), (t.q.OPEN, 89, False)):
            old, new = example()
            old['raw'] = old['whole'] = prior
            self.assertEqual(t.choose(old, new), prior)
        old, new = example()
        old['raw'] = t.s.BASE  # veto, not a power failure
        self.assertEqual(t.choose(old, new), t.s.ABSTAIN)


if __name__ == '__main__':
    unittest.main()
