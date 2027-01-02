# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import cw70
import cw70_transfer as fresh
from cw70_shadow import deletions
from cw70_transfer_audit import ordered


class FixedScore(unittest.TestCase):
    def test_transfer_roster(self):
        v = list(fresh.roster())
        self.assertEqual(len(v), 64)
        self.assertEqual(len({(n, m) for n, m, _ in v}), 64)
        self.assertFalse(set(fresh.DRAWS) & set(cw70.DRAWS))
        for j, (n, m, arm) in enumerate(v):
            if m.endswith('6'):
                self.assertEqual(v[j-2], (n, m[:-1]+'4', 1-arm))
        self.assertLess(fresh.ORDER.index('combined6'), fresh.ORDER.index('second4'))

    def test_audit_prefix(self):
        rows = list(fresh.roster())
        names = [f'{n}-{name}' for n, name, _ in rows]
        for size in range(1, len(rows)+1):
            self.assertEqual(ordered(set(names[:size])), rows[:size])
        for incomplete in (set(), set(names[1:]), set(names) | {'extra'}):
            with self.assertRaises(ValueError):
                ordered(incomplete)

    def test_transfer_depth(self):
        a, z = [1.25]*31232, [.25]*31232
        w = dict(dual=a, null=z, nullcw=z)
        for d in (4, 6):
            y = a[:]
            for start, db in ((13952, d), (19072, 7)):
                for i in range(5120):
                    g = min(96, i, 5119-i)/96
                    y[start+i] = .25+1-g+g*10**(-db/20.)
            w['dip'+str(d)] = y
            fresh.samples(w, 'dip'+str(d))
        y[21000] += .001
        with self.assertRaises(ValueError):
            fresh.samples(w, 'dip6')

    def test_uniform(self):
        self.assertEqual(deletions([1., 2.]*20), ((1., 2.), (1., 2.), 37))

    def test_concentrated(self):
        # Dropping three of four also erases all support in one half.
        for pos, kept in ((0, 35), (18, 34), (36, 35)):
            v = [0.]*40
            v[pos:pos+4] = [1.]*4
            self.assertEqual(deletions(v)[1:], ((0., 0.), kept))

    def test_abstain_and_invalid(self):
        self.assertEqual(deletions([None, .5]*20), ((0., .5), (0., .5), 0))
        for v in ([1.]*39, [float('nan')]*40):
            with self.assertRaises(ValueError):
                deletions(v)
