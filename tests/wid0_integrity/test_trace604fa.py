# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from trace604fa import differences, parse
from stop604fb import count


class TestTrace(unittest.TestCase):
    def test_split(self):
        self.assertEqual(count('00ff','01ff4b'),(1,'4b'))
        self.assertEqual(count('00ff',''),(0,''))
        self.assertEqual(count('00ff','00'),(0,''))

    def test_boundaries(self):
        first = 'Q 0 0x1p+0\n'+'S 0x1p+0\n'*40+'B 0x1p-3 0 1\n'
        both = (first+first.replace('Q 0','Q 1')).encode()
        rows = parse(both)
        self.assertEqual(rows[0][1][0][1:],[.125,0,1,None])
        with self.assertRaises(AssertionError):
            parse(both.replace(b'S 0x1p+0\n',b'',1))
        self.assertEqual(differences([1,2,3],[0,2,4]),[0,2])

    def test_wire_order(self):
        from stop604fb import damage
        t='00'*24
        self.assertEqual(damage(t,4,['000000004b','100000004a']),((0,1),(0,1)))
        self.assertEqual(damage(t,5,['65a5b2ffff','65a5b30000']),((0,0),(0,1)))
