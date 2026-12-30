# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from teacher604gd import controls,decode,edits,h,np


class Teacher(TestCase):
    def test_edits(self):
        target='ffe1023045'
        words=edits(target)
        self.assertEqual(len(set(words)),40)
        self.assertEqual([(int(x,16)^int(target,16)).bit_count() for x in words],[1]*40)

    def test_exact_channel(self):
        for target in ('13579abcde','0000000000','fffffffffe'):
            z=np.zeros((40,15,4),complex)
            used=np.zeros((40,15))
            used[:,7]=1
            z[np.arange(40),7,h.labels(target)]=1+2j
            self.assertEqual(decode(target,z,used),target)

    def test_nearest_breaks_tie_lexically(self):
        target='0000000000'
        opts=[(f'{(i<<34)+j:010x}',target,target) for i in range(64) for j in range(24,0,-1)]
        chosen=controls(target,opts)
        self.assertEqual(chosen[:-1],opts[::384])
        self.assertEqual(chosen[-1][0],'0000000001')
