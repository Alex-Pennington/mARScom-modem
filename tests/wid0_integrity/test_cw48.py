# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from unittest.mock import patch

import cw48 as c


class Tail(unittest.TestCase):
    def test_position(self):
        good = bytes(14)
        c.check_end(10, 10, 10, 0, 0, good)
        for args in ((0, 0, 0, 0, 0), (10, 9, 10, 0, 0), (10, 10, 10, 1, 0),
                     (10, 10, 10, 0, 1)):
            with self.assertRaises(ValueError):
                c.check_end(*args, good)
        for msg in (good[:-1], c.audit.MARKER+bytes(10),
                    (0x4b65a5b2 << 3).to_bytes(14, 'big')):
            with self.assertRaises(ValueError):
                c.check_end(10, 10, 10, 0, 0, msg)

    @patch('cw48.cw18.evidence', return_value=(7, 9, True, 10, []))
    def test_observer(self, evidence):
        msg = bytes(14)
        tail = c.audit.MARKER[1:]+bytes(2)
        data = msg+b'\xc4'+tail
        native = '0 0 1 0 1 0 1 7 17 1 0 -1 4 3 1 10 nine-fixed '+data.hex()
        def word(arm, w):
            return f'{arm} .50 1 0 {w} {w} {w}'
        rows = ['-', native, native, 'prefix 0', 'ends 10 -1 -1 10 1 0 0 1',
                native, 'observe 10 10 0 0 8']
        for count in (40, 20):
            rows.append(f'{count} {count} 0 0 1 0 1 7 17 1 1 112 4 0 0 -1 - '+msg.hex())
        value = int.from_bytes(tail, 'big')
        for a in (1, 2):
            rows.extend(word(a, v) for v in (0, 0, 75, value))
        rows.extend(['-']*4+[word(0, 0), word(0, 0), '0 .26 1 0 8 9 196', word(0, value)])
        self.assertEqual(c.observe(rows, [], msg), rows[:6]+rows[17:])
        for i in [9, 11, 12, 15, 16, 21, 23, 24]:
            bad = rows.copy()
            bad[i] = bad[i].rsplit(' ', 1)[0]+' 99'
            with self.assertRaises(ValueError):
                c.observe(bad, [], msg)
