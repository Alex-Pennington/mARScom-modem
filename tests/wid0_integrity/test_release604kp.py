# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import numpy as np

import release604kp as p


class Release(TestCase):
    def setUp(self):
        base = np.zeros((2, 80))
        full = np.ones_like(base)
        mask = ~np.isin(p.q.cube.WIRE, p.s.DIGITS[4:])
        self.prior = base, full, base.copy(), full, mask

    def test_both_positions_on_every_path(self):
        upgraded = p.release(self.prior)
        self.assertEqual(list(np.flatnonzero(self.prior[-1] ^ upgraded[-1])), [19, 48])
        for i in (19, 48):
            self.prior[2][1, i] = 1
            with self.assertRaisesRegex(ValueError, 'both positions'):
                p.release(self.prior)
            self.prior[2][1, i] = 0

    def test_wrong_domain(self):
        with self.assertRaises(ValueError):
            p.ends(self.prior, 0)
        with self.assertRaises(ValueError):
            p.h.ends(p.release(self.prior), 0)

    def test_identity(self):
        old = set(p.k.PATHS) | set(range(31))
        new = old | {1291}
        data = dict.fromkeys(p.k.PATHS, 'unique')
        data.update(dict.fromkeys(range(24), 'single'))
        data.update(dict.fromkeys(range(24, 31), 'mixture'))
        data[1291] = 'single'
        self.assertEqual(len(p.access(old, new, data)), 32)
        data[0], data[87] = data[87], data[0]
        with self.assertRaises(ValueError):
            p.access(old, new, data)

    def test_same_width_lost_challenger(self):
        def fake(counts):
            return {i: list(range(n)) for i, n in zip(p.h.WATCH, counts, strict=True)}
        small, large = fake(p.h.COUNTS), fake(p.COUNTS)
        p.compare(small, large)
        large[366][0] = -1
        with self.assertRaises(ValueError):
            p.compare(small, large)

    def test_all_32_exclusions_required(self):
        with self.assertRaisesRegex(ValueError, 'individual'):
            p.h.check(None, None, list(range(31)), None, endpoints=p.ends, count=32)
        with self.assertRaisesRegex(ValueError, 'full tally'):
            p.h.check(None, None, list(range(32)), lambda _: ('witness', []),
                      endpoints=p.ends, count=32)
