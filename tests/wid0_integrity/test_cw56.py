# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from contextlib import redirect_stdout
from io import StringIO
import cw56 as c


class MatchedDamage(unittest.TestCase):
    def test_marker_and_payload(self):
        self.assertEqual(c.compare(0x0301,0x0507),(2,2,1,2,3))
        self.assertEqual(c.compare(0xf0000000ff,0xf000000001),(4,4,4,0,1))

    def test_unaffected_passes(self):
        for size in (14,15):
            msg = bytes(range(size))
            frame = (msg+c.audit.MARKER).ljust(20,b'\0')
            rows = [(int.from_bytes(frame[k:k+5],'big'),)*3 for k in range(0,20,5)]
            with redirect_stdout(StringIO()):
                with self.assertRaises(ValueError):
                    c.damage(rows,msg)
                rows[2] = tuple(k^0x803 for k in rows[2])
                self.assertEqual(c.damage(rows,msg),0x803)
                for i in (0,1,3):
                    bad = rows.copy()
                    bad[i] = (rows[i][0]^1,*rows[i][1:])
                    with self.assertRaises(ValueError):
                        c.damage(bad,msg)
                if size==14:
                    rows[2] = tuple(k^3 for k in rows[2])
                    with self.assertRaises(ValueError):
                        c.damage(rows,msg)
