# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
import cw57 as c


class Confirm(unittest.TestCase):
    def test_views(self):
        native = [(2,)*3,(3,)*3,(4,5,6),(0x4b65a5b200,)*3]
        correct = native.copy()
        correct[2] = (5,)*3
        views = [correct]*4
        self.assertEqual(c.agreement(native,views),b''.join(k.to_bytes(5,'big') for k in (2,3,5)))
        self.assertIsNone(c.agreement(native,views[:3]))
        self.assertIsNone(c.agreement(correct,views))
        for j in range(4):
            for i in range(4):
                for k in range(3):
                    bad = [v.copy() for v in views]
                    word = list(bad[j][i])
                    word[k] ^= 1
                    bad[j][i] = tuple(word)
                    self.assertIsNone(c.agreement(native,bad))
        for j in (0,1,3):
            changed = native.copy()
            changed[j] = (7,)*3
            self.assertIsNone(c.agreement(changed,views))
        wrong_pad = native[:3]+[(0x4b65a5b201,)*3]
        self.assertIsNone(c.agreement(wrong_pad,[correct[:3]+wrong_pad[3:]]*4))
