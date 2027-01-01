# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
import cw51 as c


class Observation(unittest.TestCase):
    def test_whole_frame(self):
        msg = bytes(range(15))
        frame = msg+c.audit.MARKER+b'\0'
        out = '0 0 1 0 1 7 17 1 1 120 4 0 0 -1 - '+msg.hex()
        rows = ['adjacent 6000 6000 6000 0 0 8','40 80 '+out,'20 40 '+out]
        for arm in (1,2):
            for k in range(0,20,5):
                v = int.from_bytes(frame[k:k+5], 'big')
                rows.append(f'{arm} .5 1 0 {v} {v} {v}')
        c.observe(rows, msg)
        for i in range(1,11):
            altered = rows.copy()
            altered[i] = altered[i].rsplit(' ',1)[0]+' '+('ff'*15 if i<3 else '1')
            with self.assertRaises(ValueError):
                c.observe(altered, msg)
        for a in ['adjacent 6000 5999 6000 0 0 8','adjacent 6000 6000 6000 1 0 8']:
            with self.assertRaises(ValueError):
                c.observe([a]+rows[1:],msg)
        self.assertEqual(c.split(['x']+rows+['local 2']), (['x','local 2'],rows))
        with self.assertRaises(ValueError):
            c.split(rows+['local 1'])
        with self.assertRaises(ValueError):
            c.split(rows+rows+['local 2'])
