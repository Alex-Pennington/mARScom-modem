# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
import cw20 as d


class CW20(unittest.TestCase):
    def test_split(self):
        a, b, c = [set(d.roster(i)) for i in range(3)]
        self.assertEqual([len(x) for x in (a, b, c, a|b|c)], [9, 18, 18, 45])
        self.assertTrue(a <= set(d.cw19.roster()))
        self.assertFalse((b|c) & set(d.cw19.roster()))

    def test_gate(self):
        x = d.cw08.c.parse('0 0 1 1925 1 0 1 7 17 1 1 120 4 3 1 8837 nine-fixed '+'41'*15)
        v = int.from_bytes(b'A'*5, 'big')
        word = f'0 0.28 0 0 {v+1} {v} {v}'
        w = [word]*3

        def trace(start=40, size=8):
            return ([f'{n} {i*256} {n//128} 1' for n in (256, 512)
                     for i in range(start, start+size)]+['activity 3 8 8 8 8', 'scan 1'])

        t = trace()
        self.assertTrue(d.flag(x, w, t))
        for z in (trace(39), trace(52, 7), trace(53), trace(20),
                  t[:-2]+['activity 1 8 8 8 8', 'scan 1']):
            self.assertFalse(d.flag(x, w, z))
        for bad in [word.replace('.28', '.32'), word.replace('.28', '.24'),
                    word.replace(' 0 0 ', ' 1 0 '), word.replace(str(v+1), str(v))]:
            self.assertFalse(d.flag(x, w[:2]+[bad], t))
        for y in (x._replace(eom=0), x._replace(end=112), x._replace(raw=83),
                  x._replace(got=b'B'*15), x._replace(got=x.got[:14], end=112)):
            self.assertFalse(d.flag(y, w, t))
