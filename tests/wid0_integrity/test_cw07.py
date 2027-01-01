# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import cw07 as d


class CW07(unittest.TestCase):
    def test_roster(self):
        a, b = (set(d.roster(i)) for i in (0, 1))
        self.assertEqual((len(a), len(b), len(a | b)), (26, 26, 52))
        self.assertFalse((a | b).intersection(set(d.d.roster(0)) | set(d.d.roster(1)) | set(d.d.roster(2))))
        for group in [a, b]:
            for n in {s for s, mode in group}:
                self.assertTrue({'dual', 'early', 'late', 'full'} <= {m for s, m in group if s == n})

    def test_gain_requires_exact_twin(self):
        pairs = {1: dict(dual='EE', early='ME', late='MM', full='MM'),
                 2: dict(dual='MM', early='EE', late='ME', full='ME'),
                 3: dict(dual='EE', early='EE', late='ME', full='ME')}
        self.assertEqual(d.gain_seeds(pairs), [3])

    def test_superposition(self):
        waves = {m: [v]*31232 for m, v in zip(('dual', 'early', 'late', 'full'), (1, 2, 3, 4))}
        d.superposition(waves)
        waves['late'][8880] += 1.e-8
        with self.assertRaises(ValueError):
            d.superposition(waves)

    def test_exclusions(self):
        payload = '41'*15
        idle = '0 0 0 0 0 -1 -1 0 0 0 0 -1 0 0 0 -1 - -'
        head = '0 0 1 1920 1 1 1 7 83 '
        rows = [payload+' 20 1 100 100 0 0',
                head+'1 1 120 2 3 1 8832 nine-fixed '+payload, idle, idle]
        self.assertEqual(d.audit(26126104, 'other', rows)[1], 'EE')
        rows[1] = rows[1][:-2]+'42'
        self.assertEqual(d.audit(26126104, 'othercw', rows)[1], 'WW')
        for m in ('null', 'nullcw', 'cut'):
            with self.assertRaises(ValueError):
                d.audit(26126104, m, rows)
        rows[1] = head+'0 0 -1 0 1 1 8832 single-fixed -'
        with self.assertRaises(ValueError):
            d.audit(26126104, 'null', rows)
