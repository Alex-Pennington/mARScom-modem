# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from trace604et import word, damage, MARKER


class TestTrace(TestCase):
    def test_split(self):
        ref = '0'*96
        for j, payload_bits, marker_bits in [(9, 24, 16), (10, 0, 16)]:
            target, _ = word(ref+MARKER, j)
            flipped, _ = word('f'*len(ref)+'b49a5a4d', j)
            p, m = damage(ref, j, (target, flipped, target))
            self.assertEqual(p, (0, payload_bits, 0))
            self.assertEqual(m, (0, marker_bits, 0))

    def test_fill(self):
        ref = '0'*96
        target, mask = word(ref+MARKER, 10)
        fill = mask ^ ((1 << 40)-1)
        self.assertEqual(damage(ref, 10, (target^fill,)), ((0,), (0,)))
