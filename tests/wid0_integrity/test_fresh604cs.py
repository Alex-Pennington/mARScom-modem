# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from fresh604cs import panel, grade, word


class TestFresh(unittest.TestCase):
    def test_pairs(self):
        rows = list(panel())
        self.assertEqual([s[0] for s in rows[::2]], list(range(32126441, 32126445)))
        for low, high in zip(rows[::2], rows[1::2]):
            self.assertEqual((low[1], high[1]), (-4, 8))
            self.assertEqual(low[:1]+low[2:], high[:1]+high[2:])

    def test_ends(self):
        truth = '0001'
        for r, kind in [((1, 1, 1, 16, 1, truth), 'exact'),
                        ((1, 1, 1, 16, 1, '0000'), 'wrong'),
                        ((1, 1, 1, 8, 1, '00'), 'invalid'),
                        ((1, 1, 0, -1, 1, '0000000000'), 'missing'),
                        ((1, 0, 0, -1, 0, ''), 'no-ID'),
                        ((0, 0, 0, -1, 0, ''), 'no-lock')]:
            self.assertEqual(grade(truth, r), kind)

    def test_trailing_payload(self):
        a, m = word('00'*6, 1)
        b, n = word('00'*5+'ff', 1)
        self.assertEqual(m, n)
        self.assertEqual(m.bit_count(), 8)
        self.assertEqual(((a^b)&m).bit_count(), 8)
        self.assertEqual(word('00'*6, 2), (0, 0))
