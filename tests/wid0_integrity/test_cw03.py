# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import cw02
import cw03 as c


def block(base):
    rows = []
    for seed, mode, order in c.roster(base):
        truth = 'ab'*(15-seed%2)
        end = 4*len(truth)
        good = f'1 1 {int(mode.startswith("other"))} 1 7 1 1 {end} 1 {truth}'
        empty = '0 0 -1 -1 0 0 0 -1 0 -'
        old = empty if mode.startswith('null') else good
        if mode == 'sweep' and seed == base:
            old = good[:-2]+'cd'
        fit = (160000 if base == c.BASES[0] else 95000)*(-1 if seed%2 else 1)
        if not mode.endswith('sweep'):
            fit = 0
        first, mask, fallback = (good, 3, 0) if mode == 'sweep' else (empty, 0, 1) if fit else (old, 0, 0)
        new = old if fallback else first
        arms = [f'0 0 0 0 1 1 {old} {old}', f'1 {fit} {mask} {fallback} 1 1 {first} {new}']
        digest = f'{100*seed+len(rows):064x}'
        rows.append([seed, mode, order, digest, [truth]+[arms[int(tag)] for tag in order]])
    return rows


class Sweep(unittest.TestCase):
    def test_design(self):
        a, b = [list(c.roster(n)) for n in c.BASES]
        self.assertEqual([sum(o == '01' for s, m, o in x) for x in (a,b)], [19,19])
        prior = {s for n in cw02.BASES for s, _, _ in cw02.roster(n)}
        self.assertFalse(prior & {s for s, _, _ in a+b})
        self.assertFalse({s for s, _, _ in a} & {s for s, _, _ in b})
        self.assertEqual(len(set(a+b)), 76)

    def test_paired_gate(self):
        a, b = [c.audit(block(n), n) for n in c.BASES]
        self.assertEqual(a['repairs'], [a['base']])
        self.assertTrue(c.gate([a,b]))
        for bad in ([a], [b,a], [a,a], [dict(a, errors=['id']), b],
                    [a,dict(b, net=0)], [dict(a, repairs=[]),dict(b, repairs=[])]):
            self.assertFalse(c.gate(bad))

    def test_negative_controls(self):
        n = c.BASES[0]
        rows = block(n)
        rows[0][-1][2] = rows[0][-1][2].replace('160000', '-160000')
        self.assertIn('wrong direction', str(c.audit(rows,n)['errors']))
        rows = block(n)
        rows[1][-1][1:] = [s.replace('ababab', 'cdabab') for s in rows[1][-1][1:]]
        self.assertFalse(c.audit(rows,n)['repairs'])
        self.assertTrue(c.audit(rows,n)['errors'])
        rows = block(n)
        row = next(x for x in rows if x[1] == 'nullsweep')
        idx = 1+row[2].index('1')
        row[-1][idx] = row[-1][idx].replace('0 0 -1 -1 0', '1 1 0 0 7', 1)
        self.assertIn('noise ID', str(c.audit(rows,n)['errors']))
        rows[0] = rows[1]
        with self.assertRaises(ValueError):
            c.audit(rows,n)
