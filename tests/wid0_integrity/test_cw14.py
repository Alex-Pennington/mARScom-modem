# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
import unittest

import cw12
import cw14 as d


def fixture():
    # Stock word three is wrong, two stable shadows recover it.
    out = ['41'*15+' 10 2 1 1 0 3']
    trace = []
    for arm in range(3):
        x = b'A'*10 + (b'A' if arm else b'B')*5
        out.append(('5 7 0' if arm else '0 0 1')+' 1925 1 0 1 7 17 1 1 120 4 3 1 8837 a '+x.hex())
        data = x+bytes.fromhex('4b65a5b200')
        for j in range(0, 20, 5):
            v = int.from_bytes(data[j:j+5], 'big')
            first = v+int(not arm and j == 10)
            trace.append(f'{arm} 0.5 0 0 {first} {v} {v}')
    return out+trace


class CW14(unittest.TestCase):
    def test_schedule(self):
        used = {n for g in range(3) for n, m in cw12.roster(g)}
        for g, seeds in enumerate(({26128304, 26128404}, {26128504, 26128604})):
            cases = list(d.roster(g))
            self.assertEqual({n for n, m in cases}, seeds)
            self.assertEqual(len(set(cases)), 18)
            self.assertTrue(used.isdisjoint(seeds))
            used.update(seeds)
        with self.assertRaisesRegex(ValueError, 'group'):
            list(d.roster(2))

    def test_false_proposal(self):
        lines = fixture()
        counts, pair, *_ = d.score(26128304, 'late', lines)
        self.assertEqual((counts['eligible_wrong'], counts['active_wrong'], pair), (1, 1, 'WE'))
        for word in ('42', '43'):
            lines[0] = '41'*10+word*5+' 10 2 1 1 0 3'
            with self.assertRaisesRegex(ValueError, 'unsafe proposal'):
                d.score(26128304, 'late', lines)

    def test_controls(self):
        for mode in ('dual', 'other', 'cut', 'nullcw'):
            with self.assertRaises(ValueError):
                d.score(26128304, mode, fixture())
        lines = fixture()
        lines[0] = lines[0][:-1]+'1'
        with self.assertRaisesRegex(ValueError, 'unconfirmed retry'):
            d.score(26128304, 'full', lines)

    def test_inactive_hold_and_cost(self):
        t = Counter(records=18, dual_EE=2, other_EE=2, base_ns=6, extra_ns=3, rss=65536)
        self.assertFalse(d.transfer(t))
        t['late_WE'] = 1
        self.assertTrue(d.transfer(t))
        for k in ('rss', 'extra_ns', 'records', 'dual_EE', 'other_EE'):
            with self.assertRaises(ValueError):
                d.transfer(t+Counter({k: 1}))
