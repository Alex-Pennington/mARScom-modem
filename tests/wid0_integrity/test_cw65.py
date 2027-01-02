# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
import unittest

from cw05 import Row
import cw65


class Corroboration(unittest.TestCase):
    def setUp(self):
        self.a = Row(0, 0, 1, 0, 1, 0, 1, 7, 17, 1, 1, 112, 4, 1, 1, 100., '-', b'a'*14)
        self.b = self.a._replace(got=b'a'*5+b'b'*5+b'a'*4)
        self.times = [91, 91, 91, 0, 0, 0]

    def test_match(self):
        self.assertTrue(cw65.comparable(self.a, self.b, self.times, 1))
        for bad in (dict(got=b'z'+self.b.got[1:]), dict(got=self.b.got+b'a', end=120),
                    dict(got=self.b.got[:-1]+b'z'), dict(end=111), dict(blocks=3),
                    dict(raw=18), dict(ok=0), dict(eom=0), dict(attempt=0), dict(acq=0)):
            y = self.b._replace(**bad)
            self.assertFalse(cw65.comparable(self.a, y, self.times, 1))
            self.assertFalse(cw65.comparable(y, self.a, self.times, 1))

    def test_end_symbol(self):
        for idx in range(6):
            times = self.times.copy()
            times[idx] += 1
            for arm in (1, 2):
                self.assertEqual(cw65.comparable(self.a, self.b, times, arm),
                                 idx % 3 not in (0, arm))

    def test_abstain(self):
        for margins in ((0, 1), (-1, 1), (1e-12, 1), (-1, -1e-12)):
            self.assertEqual(cw65.vote(margins), 0)
        for margins in ((1,), (1, float('nan')), (1, float('inf'))):
            with self.assertRaises(ValueError):
                cw65.vote(margins)

    def test_whole_message(self):
        pair = [(self.b.got, (-1, -1), (1, 1))]
        for truth in (self.a.got, self.b.got, self.b.got[:-1]):
            t = cw65.grade(self.a.got, pair, truth)
            self.assertEqual(t['adjusted_false'], int(truth != self.b.got))
            self.assertEqual(t['raw_false'], int(truth != self.a.got))

    def test_gate(self):
        t = Counter(swept_folds=16, accurate=16, bypass_folds=16)
        self.assertEqual(cw65.decision(t), 'inconclusive')
        t.update(conflicts=1)
        self.assertEqual(cw65.decision(t), 'inconclusive')
        t.update(adjusted_right=1)
        self.assertEqual(cw65.decision(t), 'supported offline only')
        for key in ('adjusted_false', 'spurious', 'swept_folds'):
            self.assertEqual(cw65.decision(t+Counter({key: 1})), 'reject')

    def test_disjoint(self):
        rows = list(cw65.roster())
        self.assertEqual(len(set((n, m) for n, m, _ in rows)), 40)
        self.assertEqual(set(n for n, _, _ in rows), {26143904, 26143905, 26144004, 26144005})
        self.assertEqual(sum(k for n, m, k in rows), 20)


class EarlyDecisions(unittest.TestCase):
    def test_unique(self):
        from cw65_stages import alternatives
        self.assertEqual(alternatives((9, 9, 9)), [])
        self.assertEqual(alternatives((8, 8, 9)), [8])
        self.assertEqual(alternatives((9, 8, 9)), [8])
        self.assertEqual(alternatives((7, 8, 9)), [7, 8])

    def test_sign(self):
        from cw65_stages import tally
        self.assertEqual(tally((-1, -0.05)), 'final')
        self.assertEqual(tally((0.1, 0.05)), 'earlier')
        self.assertEqual(tally((0.1, -0.05)), 'split')

    def test_projection_agreement(self):
        import numpy as np
        from cw65_stages import contrast
        rng = np.random.default_rng(4931)
        x = rng.normal(size=10240)
        pulse = rng.normal(size=(40, 4, 64)) + 1j*rng.normal(size=(40, 4, 64))
        basis = rng.integers(0, 3, (40, 40), dtype=np.uint8)
        scores, _ = contrast(x, 0, b'a'*15, [9, 2**39], basis, pulse)
        self.assertEqual(np.shape(scores), (2, 2, 2))
