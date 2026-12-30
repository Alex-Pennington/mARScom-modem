# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from exchange604fc import distance, split
from tail604fd import fill


class Exchange(TestCase):
    def test_split(self):
        trial=b'Q 0 0x1p+0\nTrial -1\n'+b'S 0x1p+0\n'*40
        trial+=b'B 0x1p-2 1 0\nD 0000000000 0000000001 0000000001\n'
        trial+=b'Result 1 360 10\nQ 1 0x1p+0\nTrial -1\n'
        t,_=split(trial)
        self.assertEqual(distance(t[-1][1][0][4],['0']*3),[0,1,1])
        with self.assertRaises(AssertionError):
            split(trial.replace(b'1 360',b'1 320'))

    def test_fill(self):
        self.assertEqual(fill(224,5,['ffffffffff']),[0])
        self.assertEqual(fill(224,6,['ffffffffff','ffff000000']),[24,0])
        self.assertEqual(fill(192,5,['ffffffffff']),[16])
