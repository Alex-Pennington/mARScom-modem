# SPDX-License-Identifier: GPL-3.0-or-later
from contextlib import redirect_stdout
from io import StringIO
import unittest
import cw55 as c


class ShortStop(unittest.TestCase):
    def setUp(self):
        self.msg = bytes(range(15))
        v = int.from_bytes(self.msg[:5],'big')
        x = '0 0 1 0 1 0 1 7 17 1 0 -1 1 3 1 8856 nine-fixed '+self.msg[:5].hex()
        self.native = ['cost', x, x, 'prefix 0']+['idle']*4+[
            f'0 .9 1 0 {v} {v} {v}', '0 .2 1 1 8 7 7']
        out = '0 0 1 0 1 7 17 1 1 120 4 0 0 -1 - '+self.msg.hex()
        self.extra = ['second 7 1856 5696 5696 0 0 8','40 80 '+out,'20 40 '+out]
        frame = self.msg+c.cw51.audit.MARKER+b'\0'
        for arm in (1,2):
            for j in range(0,20,5):
                k = int.from_bytes(frame[j:j+5],'big')
                self.extra.append(f'{arm} .8 1 0 {k} {k} {k}')

    def test_gate(self):
        self.assertTrue(c.eligible(self.native,self.msg))
        for i, bad in [(2,'changed'), (3,'prefix 1'), (8,'0 .9 1 0 1 1 1'),
                       (9,'0 .2 1 0 8 7 7'), (9,'0 .2 1 1 7 7 7')]:
            rows = self.native.copy()
            rows[i] = bad
            self.assertFalse(c.eligible(rows,self.msg))
        self.assertFalse(c.eligible(self.native,bytes(15)))

    def test_separation(self):
        a, b = self.native[:3], self.native[3:]
        self.assertEqual(c.split(a+self.extra+b),(self.native,self.extra))
        self.assertEqual(c.split(self.native),(self.native,[]))
        for rows in [a+2*self.extra+b, a+self.extra[:-1]+b, a+self.extra+['prefix 1']]:
            with self.assertRaises(ValueError):
                c.split(rows)

    def test_all_passes(self):
        with redirect_stdout(StringIO()):
            c.observe(self.extra,self.msg)
            for i, pos, value in [(0,1,'1'), (0,2,'1855'), (0,3,'5695'), (0,5,'1'),
                                  (1,0,'39'), (2,11,'112'), (2,17,'00'*15)]+[
                    (j,k,'1') for j in range(3,11) for k in (4,5,6)]:
                bad = self.extra.copy()
                fields = bad[i].split()
                fields[pos] = value
                bad[i] = ' '.join(fields)
                with self.assertRaises(ValueError):
                    c.observe(bad,self.msg)
