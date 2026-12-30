# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from transfer604ff import split


class Trace(TestCase):
    def test_missing_control(self):
        body=b'Trial -1\n'+b'S 0x1p+0\n'*40+b'B 0x1p-3 1 1\nResult 0 -1 0\n'
        raw=b'Q 0 0x1p+0\n'+body+body.replace(b'-1\nS', b'6\nS')+b'Q 1 0x1p+0\n'+body
        trials,flat=split(raw)
        self.assertEqual(trials[-1],trials[6])
        self.assertEqual(trials[6][1],[0,-1,0])
        self.assertIsNone(trials[-1][0][1][0][-1])
        with self.assertRaises(ValueError):
            split(raw[:-len(body)])
