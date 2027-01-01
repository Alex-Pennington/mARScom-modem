# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
import cw27 as d


class CW27(unittest.TestCase):
    def test_dual_gate(self):
        self.assertEqual(list(d.roster()), [(26130904, m) for m in d.PRIMARY])
        x = d.cw08.c.parse('0 0 1 1925 1 0 1 7 17 1 0 -1 2 3 1 8837 nine-fixed '+'41'*10)
        y = x._replace(eom=1, end=120, got=b'A'*15, blocks=4)
        v = int.from_bytes(b'A'*5, 'big')
        words = [f'{i} 0.7 1 0 {v} {v} {v}' for i in (1, 2) for j in range(3)]
        gate = (3, 8, True, 1, [])
        self.assertTrue(d.supported(x, y, y, words, gate))
        for g in [(1, 8, True), (3, 7, True), (3, 8, False)]:
            self.assertFalse(d.supported(x, y, y, words, (*g, 1, [])))
        for z in [x, y._replace(end=112), y._replace(got=b'B'*15), y._replace(raw=18)]:
            self.assertFalse(d.supported(x, y, z, words, gate))
        self.assertFalse(d.supported(x, y, y, words[:-1], gate))
        self.assertFalse(d.supported(y, y, y, words, gate))
