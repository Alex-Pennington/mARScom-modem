# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
import unittest

import cw16 as d


class CW16(unittest.TestCase):
    def test_schedule(self):
        used = {n for g in range(2) for n, m in d.cw15.roster(g)}
        self.assertEqual(set(d.roster(0)), {(26128804, m) for m in d.HASHES})
        self.assertEqual(len(set(d.roster(1))), 18)
        fresh = {n for n, m in d.roster(1)}
        self.assertEqual(fresh, {26129104, 26129204})
        self.assertFalse(used & fresh)
        with self.assertRaisesRegex(ValueError, 'group'):
            list(d.roster(2))

    def test_gate(self):
        totals = Counter(records=9, base_ns=10, extra_ns=5, rss=65536)
        r = dict.fromkeys(d.cw15.MODES, 'EE')
        r.update(marker='ME', both='ME', cut='control', null='control', nullcw='control')
        self.assertTrue(d.gate(0, {26128804: r}, totals))
        for mode in ('marker', 'both'):
            self.assertFalse(d.gate(0, {26128804: {**r, mode: 'MM'}}, totals))
        with self.assertRaisesRegex(ValueError, 'coverage'):
            d.gate(0, {26128804: r}, totals+Counter(records=1))
        with self.assertRaisesRegex(ValueError, 'cost'):
            d.gate(0, {26128804: r}, totals+Counter(extra_ns=1))
        fresh = {n: dict(r, marker='MM', both='MM') for n in (26129104, 26129204)}
        totals['records'] = 18
        self.assertFalse(d.gate(1, fresh, totals))
        fresh[26129204]['marker'] = 'ME'
        self.assertTrue(d.gate(1, fresh, totals))
