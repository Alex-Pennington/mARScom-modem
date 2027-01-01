# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
import cw11 as t

STOCK = t.base.parse('0 0 1 1920 1 0 1 7 17 1 1 120 4 3 1 8832 nine-fixed '+'00'*15)
ALT = STOCK._replace(got=b'\0'*5+b'A'*5+b'\0'*5)
WORD = int.from_bytes(b'A'*5, 'big')
VIEW = [None, (.32, [WORD]*3)]


class TestCW11(TestCase):
    def test_selective(self):
        words = [[], VIEW, VIEW]
        self.assertTrue(t.veto(STOCK, ALT, ALT, 3, words))
        for arm in (STOCK, ALT._replace(end=119), ALT._replace(got=b'A'*15),
                    ALT._replace(eom=0), ALT._replace(attempt=0)):
            self.assertFalse(t.veto(STOCK, arm, ALT, 3, words))
        for q, v in ((.319, [WORD]*3), (.6, [0, WORD, WORD]), (.6, [0]*3)):
            self.assertFalse(t.veto(STOCK, ALT, ALT, 3, [[], VIEW, [None, (q, v)]]))
        self.assertFalse(t.veto(STOCK, ALT, ALT, 1, words))
        wrong = ALT._replace(got=ALT.got[:-1]+b'1')
        self.assertFalse(t.veto(STOCK, wrong, wrong, 3, words))

    def test_disjoint(self):
        seen = set()
        for g, total in enumerate((4, 18, 18)):
            cases = list(t.roster(g))
            self.assertEqual(len(set(cases)), total)
            seeds = {n for n, _ in cases}
            self.assertFalse(seeds & seen)
            self.assertFalse(seeds & {26127304, 26127404, 26127004})
            seen |= seeds
