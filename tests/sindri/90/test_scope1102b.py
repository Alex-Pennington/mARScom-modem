# SPDX-License-Identifier: GPL-3.0-or-later
from types import SimpleNamespace
from unittest import TestCase

import scope1102b as b


class Coverage(TestCase):
    def test_boundaries(self):
        for mode, n, blind, control in [('150S', 2178, 6, 2160), ('300S', 4356, 13, 4320),
                                         ('600S', 3960, 90, 3825)]:
            self.assertEqual(b.omitted(mode, n), (n-blind, control))
            first = (n-blind)*8
            bits = {'150S': 90, '300S': 180, '600S': 360}[mode]
            stop = 35*(n//(bits//8))
            self.assertGreaterEqual(first//bits * 36, stop)
            self.assertLess((first-8)//bits * 36, stop)

    def test_coverage(self):
        keys = list(b.expected())
        self.assertEqual(len(keys), 4653)
        self.assertEqual(len(set(keys)), len(keys))
        cc = SimpleNamespace(REAL='real', CONTENT_WRONG='wrong', UNVERIFIED='partial')
        one = ('600L', 720, 719, 128, 'absent', 'real', 720, 2)
        cases = [[one], [one, one], [one[:-1]+(0,)],
                     [('600L', 720, 719, 128, 'weak', 'partial', 720, 2)],
                     [('600S', 90, 89, 128, 'absent', 'real', 90, 2)]]
        reasons = ['incomplete', 'repeated', 'unexpected symbol', 'different result', 'different result']
        for rows, reason in zip(cases, reasons, strict=True):
            with self.assertRaisesRegex(ValueError, reason):
                b.verify(cc, rows)

    def test_budget(self):
        cc = SimpleNamespace(eom_blocks=lambda m, n: 196, block_bytes=lambda m: 11)
        self.assertEqual(b.geometry(cc, '150S', 2178, 'drift'),
                         (198, 35, 'covered by the blocks', 7055))
        cc.eom_blocks = lambda m, n: 199
        with self.assertRaises(ValueError):
            b.geometry(cc, '150S', 2178, 'drift')
