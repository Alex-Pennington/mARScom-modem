# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import cw08 as d


class CW08(unittest.TestCase):
    def setUp(self):
        self.x = d.c.parse('0 0 1 1925 1 0 1 7 17 1 1 120 4 3 1 8837 nine-fixed '+'41'*15)
        self.y = self.x._replace(got=b'A'*10+b'B'*5)
        a, b = (int.from_bytes(bytes([i])*5, 'big') for i in [65, 66])
        self.words = [[(), (), (a+1, a, a)], [(), (), (b, b, b)], [(), (), (b, b, b)]]

    def test_proposal(self):
        x, y, w = self.x, self.y, self.words
        self.assertTrue(d.proposal(x, y, y, w))
        for change in [y._replace(end=112), y._replace(got=b'B'*15),
                       y._replace(attempt=0), y._replace(eom=0), x]:
            self.assertFalse(d.proposal(x, y, change, w))
            self.assertFalse(d.proposal(x, change, change, w))
        for i in range(3):
            bad = [arm[:] for arm in w]
            a, b, c = bad[i][2]
            bad[i][2] = (b, b, c) if i == 0 else (a+1, b, c)
            self.assertFalse(d.proposal(x, y, y, bad))

    def test_partial_word(self):
        x = self.x._replace(end=112, got=self.x.got[:14])
        y = self.y._replace(end=112, got=self.y.got[:14])
        self.assertFalse(d.proposal(x, y, y, self.words))

    def test_schedule(self):
        a, b, c = [set(d.roster(i)) for i in range(3)]
        self.assertEqual([len(q) for q in (a, b, c, a|b|c)], [4, 26, 26, 56])
        self.assertTrue(a <= set(d.cw07.roster(0)))
        earlier = set(d.cw07.roster(0)) | set(d.cw07.roster(1))
        self.assertFalse((b|c) & earlier)

    def test_no_delivery_override(self):
        line = '0 0 0 0 0 -1 -1 0 0 0 0 -1 0 0 0 -1 - -'
        meta = '41'*15+' 1 1 1 1 1 0'
        with self.assertRaisesRegex(ValueError, 'receipt'):
            d.audit(26126304, 'dual', [meta, line, line, line])
