# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
import cw23 as d


class CW23(unittest.TestCase):
    def test_scope(self):
        self.assertEqual(list(d.roster()), [(26130104, m) for m in d.PRIMARY])
        self.assertEqual(set(d.PRIMARY), set(d.PINS22))
        self.assertEqual(len(set(v[0] for v in d.PINS22.values())), 4)

    def test_gate(self):
        x = d.cw08.c.parse('0 0 1 1925 1 0 1 7 17 1 1 120 4 3 1 8837 nine-fixed '+'41'*15)
        v = int.from_bytes(b'A'*5, 'big')
        word = f'0 0.28 1 0 {v+1} {v+2} {v}'
        w = [word]*3

        def trace(start=40, size=8):
            return ([f'{n} {i*256} {n//128} 1' for n in (256, 512)
                     for i in range(start, start+size)]+['activity 3 8 8 8 8', 'scan 1'])

        t = trace()
        self.assertEqual(d.flag(x, w, t), 2)
        for z in (trace(39), trace(52, 7), trace(53), trace(20),
                  t[:-2]+['activity 1 8 8 8 8', 'scan 1']):
            self.assertEqual(d.flag(x, w, z), -1)
        for bad in [word.replace('.28', '.32'), word.replace('.28', '.24'),
                    word.replace(' 1 0 ', ' 0 0 '), word.replace(str(v+1), str(v+2))]:
            self.assertEqual(d.flag(x, w[:2]+[bad], t), -1)
        for y in (x._replace(eom=0), x._replace(end=112), x._replace(raw=83),
                  x._replace(got=b'B'*15), x._replace(got=x.got[:14], end=112)):
            self.assertEqual(d.flag(y, w, t), -1)

    def test_agreement(self):
        x = d.cw08.c.parse('0 0 1 1925 1 0 1 7 17 1 1 120 4 3 1 8837 nine-fixed '+'41'*15)
        y = x._replace(got=b'A'*10+b'B'*5)
        stages = [(1, 2, [0]*3), (2, 2, [0]*3)]
        self.assertTrue(d.stable(x, [y, y], 2, stages, y.got))
        for z in (x, y._replace(end=119), y._replace(eom=0), y._replace(raw=18)):
            self.assertFalse(d.stable(x, [y, z], 2, stages, y.got))
        for bad in (stages[:1], stages+stages, [stages[0], (2, 2, [1, 0, 0])]):
            self.assertFalse(d.stable(x, [y, y], 2, bad, y.got))
        self.assertFalse(d.stable(y._replace(got=b'C'*15), [y, y], 2, stages, y.got))
        self.assertFalse(d.stable(x, [y], 2, stages, y.got))
