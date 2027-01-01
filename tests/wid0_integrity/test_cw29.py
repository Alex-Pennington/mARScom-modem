# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
import cw26
import cw28
import cw29 as d


class CW29(unittest.TestCase):
    def test_strata(self):
        s, a, b = [set(d.roster(i)) for i in range(3)]
        self.assertEqual([len(x) for x in (s, a, b, s|a|b)], [5, 18, 18, 41])
        self.assertTrue(s <= set(cw28.roster(0)))
        self.assertNotIn((26131404, 'combined'), s)
        for i in range(2):
            self.assertFalse((a|b) & set(cw28.roster(i)))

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
        native = local.copy()
        native[2] = f'0 0.36 1 0 {b+1} {a} {a}'
        self.assertFalse(cw26.veto(x, 2, arms, native))
        self.assertTrue(d.veto(x, 2, arms, native))
        hits = [f'{n} {i*256} {n//128} 1' for n in (256, 512) for i in range(40, 48)]
        scan = hits+['activity 3 8 8 8 8', 'scan 10']
        self.assertEqual(d.flag(x, native, scan), 2)
        self.assertEqual(d.cw23.flag(x, native, scan), -1)
        self.assertEqual(d.flag(x, native, scan[1:]), -1)
        native[2] = f'0 0.36 1 0 {a} {a} {a}'
        self.assertEqual(d.flag(x, native, scan), -1)
        self.assertFalse(d.veto(x, 2, arms, native))
        for i in (5, 8):
            v = local.copy()
            v[i] = v[i].replace(str(b), str(b+2), 1)
            self.assertFalse(d.veto(x, 2, arms, v))

    def test_prior_pin_only_for_selected(self):
        key = 'binary unchanged source'
        old = ('5c7e8af536d0d51ffa180f6df1d30c57d29913da1929ac132c82f1641da7c437 unchanged '
               'daaa3bafef90010ba5b2ca48f58e4b0946583452c7ffd1a5394e9565b7519f4a')
        self.assertTrue(d.valid_pin(key, key, False))
        self.assertTrue(d.valid_pin(old, key, True))
        self.assertFalse(d.valid_pin(old, key, False))
        self.assertFalse(d.valid_pin(old.replace('unchanged', 'edited'), key, True))
