# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
import cw10 as t

MISS = '0 0 0 0 0 -1 -1 0 0 0 0 -1 0 0 0 -1 - -'
EXACT = '0 0 1 1944 1 0 1 7 17 1 1 8 1 3 1 8856 nine-fixed 58'
VIEW = '40 68 '+EXACT.replace('0 0 1 ', '0 5 1 ', 1)


class TestCW10(TestCase):
    def test_coverage(self):
        seen = set()
        for g, count in enumerate((4, 20, 20)):
            cases = list(t.roster(g))
            self.assertEqual(len(set(cases)), count)
            seeds = {n for n, _ in cases}
            self.assertFalse(seen & seeds)
            self.assertTrue(all(n % 100 == 4 and n != 26127004 for n in seeds))
            seen |= seeds

    def test_dual_gate(self):
        a = t.view(VIEW, True)
        self.assertTrue(t.select(a, a))
        for fields in (dict(got=b'Y'), dict(end=7), dict(data=8881), dict(eom=0)):
            self.assertFalse(t.select(a, a._replace(**fields)))
        for s in (VIEW.replace('0 5 1 ', '0 1 1 '), VIEW.replace('40 68', '31 68'),
                  VIEW.replace('nine-fixed', 'single-fixed')):
            with self.assertRaises(ValueError):
                t.view(s, True)

    def test_truth_and_protection(self):
        lines = ['8 2 9 1 1', MISS, VIEW, VIEW, EXACT]
        self.assertEqual(t.audit('full', b'X', lines)[0], 'ME')
        for mode in ('cut', 'us', 'uscw', 'one', 'null', 'nullcw'):
            with self.assertRaises(ValueError):
                t.audit(mode, b'X', lines)
        with self.assertRaises(ValueError):
            t.audit('full', b'Y', lines)
        with self.assertRaises(ValueError):
            t.audit('full', b'X', [lines[0], EXACT, VIEW, VIEW, EXACT])
        with self.assertRaises(ValueError):
            t.audit('full', b'X', [lines[0], MISS, VIEW, VIEW, MISS])
