# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
import cw25
import cw26 as d


class CW26(unittest.TestCase):
    def test_strata(self):
        s, a, b = [set(d.roster(i)) for i in range(3)]
        self.assertEqual([len(x) for x in (s, a, b, s|a|b)], [4, 18, 18, 40])
        self.assertTrue(s <= set(cw25.roster(1)))
        self.assertIn((26130504, 'combined'), s)
        for i in range(3):
            self.assertFalse((a|b) & set(cw25.roster(i)))

    def test_veto(self):
        x = d.cw08.c.parse('0 0 1 1925 1 0 1 7 17 1 1 120 4 3 1 8837 nine-fixed '+'41'*15)
        y = x._replace(got=b'A'*10+b'B'*5)
        arms = [(40, 40, y), (20, 20, y)]
        a = int.from_bytes(b'A'*5, 'big')
        b = int.from_bytes(b'B'*5, 'big')
        local = []
        for arm in (0, 1, 2):
            local += [f'{arm} 0.8 1 0 {a} {a} {a}']*2
            local += [f'{arm} 0.29 1 0 {b+1} {b} {a}' if arm == 0
                      else f'{arm} 0.74 1 0 {b} {b} {b}']
        self.assertTrue(d.veto(x, 2, arms, local))
        self.assertFalse(d.veto(x, -1, arms, local))
        for z in [x, y._replace(eom=0), y._replace(got=b'C'*15), y._replace(end=112)]:
            self.assertFalse(d.veto(x, 2, [arms[0], (20, 20, z)], local))
        three = local.copy()
        three[2] = f'0 0.29 1 0 {b+1} {b+2} {a}'
        self.assertFalse(cw25.veto(x, 2, arms, three))
        self.assertTrue(d.veto(x, 2, arms, three))
        three[2] = f'0 0.29 1 0 {a} {b+2} {a}'
        self.assertFalse(d.veto(x, 2, arms, three))
        three[2] = f'0 0.29 1 0 {b+1} {a} {a}'
        self.assertFalse(d.veto(x, 2, arms, three))
        for i in (5, 8):
            v = local.copy()
            v[i] = v[i].replace(str(b), str(b+2), 1)
            self.assertFalse(d.veto(x, 2, arms, v))
