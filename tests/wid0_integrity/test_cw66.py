# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
from unittest.mock import patch
import unittest

import numpy as np

from cw05 import Row
import cw66


class SecondWord(unittest.TestCase):
    def setUp(self):
        self.word = (9).to_bytes(5, 'big')
        self.msg = b'abcde'+self.word+b'wxyz'
        self.bad = b'abcde'+bytes(5)+b'wxyz'
        self.pair = ('early', 9, (-.1, -.01), (.03, .11))

    def test_wrong_final(self):
        t = cw66.grade(self.bad, [self.pair], self.msg)
        self.assertEqual((t['opportunities'], t['adjusted_alternative'], t['raw_false']), (1, 1, 1))
        with self.assertRaises(ValueError):
            cw66.decision(t)

    def test_other_damage_or_length(self):
        for wrong in (self.bad[:-1], self.bad+b'x', b'z'+self.bad[1:], self.bad[:-1]+b'x'):
            t = cw66.grade(wrong, [self.pair], self.msg)
            self.assertEqual((t['opportunities'], t['adjusted_false'], t['damaged_elsewhere']),
                             (0, 1, 1))

    def test_split(self):
        t = cw66.grade(self.bad, [(*self.pair[:3], (.03, -.01))], self.msg)
        self.assertEqual((t['opportunities'], t['adjusted_alternative'], t['adjusted_abstain']),
                         (1, 0, 1))

    def test_retain_exact(self):
        t = cw66.grade(self.bad, [self.pair], self.bad)
        self.assertEqual((t['raw_native'], t['adjusted_false']), (1, 1))
        self.assertEqual(cw66.decision(t), 'reject')
        self.assertEqual(cw66.decision(Counter()), 'inconclusive')

    def test_no_frame(self):
        with self.assertRaises(ValueError):
            cw66.grade(None, [self.pair], self.msg)
        self.assertFalse(cw66.grade(None, [], self.msg)['opportunities'])

    def test_duplicate(self):
        x = Row(0, 0, 1, 0, 1, 0, 1, 7, 17, 1, 1, 112, 4, 1, 1, 100., '-', self.bad)
        raw, adj = self.pair[-2:]
        views = [(self.msg, raw, adj)]
        with (patch.object(cw66, 'measure', return_value=((100, [], []), self.bad,
                                                        Counter(native_end=1), views)),
              patch.object(cw66.cw59.cw05, 'parse', return_value=x),
              patch.object(cw66.cw62, 'recovery', return_value=((9, 9, 0),)),
              patch.object(cw66, 'contrast', return_value=(([raw], [adj]), 2))):
            result = cw66.compare((['']*3, []), None, None, None)
        self.assertEqual(result[-1], [('both', 9, raw, adj)])

    def test_depth(self):
        lo, hi = cw66.cw61.START, cw66.cw61.STOP
        a = np.ones(31232)
        z = np.zeros_like(a)
        r = np.arange(hi-lo)
        for db in (8, 6):
            y = a.copy()
            y[lo:hi] += (10**(-db/20)-1)*np.minimum(1, np.minimum(r, len(r)-r-1)/96.)
            w = dict(dual=a.tolist(), null=z.tolist(), dip=y.tolist())
            if db == 8:
                cw66.samples(w, 'dip')
            else:
                with self.assertRaises(ValueError):
                    cw66.samples(w, 'dip')

    def test_roster(self):
        rows = list(cw66.roster())
        self.assertEqual(len({(n, m) for n, m, _ in rows}), 40)
        self.assertEqual({n for n, _, _ in rows}, {26144104, 26144105, 26144204, 26144205})
        self.assertEqual(sum(j for _, _, j in rows), 20)

class Intervention(unittest.TestCase):
    def test_held_out(self):
        from cw66_intervention import extrapolate
        a = np.random.default_rng(1).normal(size=5120)
        for j in (0, 1):
            z, indices, values = extrapolate(a, j)
            changed = a.copy()
            changed[indices] *= -4
            b, target, result = extrapolate(changed, j)
            self.assertEqual(z, b)
            np.testing.assert_array_equal(indices, target)
            np.testing.assert_array_equal(values, result)

    def test_gate_and_scope(self):
        from cw66_intervention import remove
        fields = '0 0 1 1920 1 0 1 7 17 1 0 -1 1 2 1 100'.split()
        x = np.zeros(11000)
        self.assertIs(remove(x, fields)[0], x)
        x[5220:10340] = np.sin(2*np.pi*1800*np.arange(5120)/9600)
        y, strength = remove(x, fields)
        self.assertGreater(min(strength), .99)
        self.assertLess(abs(y[5320:10240]).max(), 1e-7)
        np.testing.assert_array_equal(x[:5220], y[:5220])
        np.testing.assert_array_equal(x[10340:], y[10340:])
        fields[10:13] = ['1', '120', '4']
        np.testing.assert_array_equal(remove(x, fields)[0], y)
        fields[4] = '0'
        self.assertIs(remove(x, fields)[0], x)

    def test_stop(self):
        from cw66_intervention import guard
        for before, after, mode in [('EEEE', 'EEEM', 'third'), ('MMMM', 'EEWE', 'combined'),
                                    ('MMMM', 'MEEE', 'partial')]:
            with self.assertRaises(ValueError):
                guard(before, after, mode)
        guard('MMMM', 'EEEE', 'combined')


class FreshTransfer(unittest.TestCase):
    def test_no_prior_end(self):
        from cw66_transfer import eligible
        miss = '0 0 1 1920 1 0 1 7 17 1 0 -1 1 2 1 100 - -'
        end = miss.replace('17 1 0 -1', '17 1 1 120')
        for i in (-1, 2, 3, 6):
            for arm in (0, 1):
                rows = [[['reads', 'metadata', miss, miss, 'prefix 1', 'ends', miss], []]
                        for _ in range(2)]
                if i > 0:
                    rows[arm][0][i] = end
                self.assertEqual(eligible(rows), i < 0)

    def test_fresh(self):
        from cw66_transfer import roster
        rows = list(roster())
        self.assertEqual(len({(n, m) for n, m, _ in rows}), 40)
        self.assertTrue({n for n, _, _ in rows}.isdisjoint(n for n, _, _ in cw66.roster()))
        self.assertEqual(sum(order for _, _, order in rows), 20)
