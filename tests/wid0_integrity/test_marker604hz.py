# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from marker604hz import EOM, classify, first_marker, errors


class Marker(unittest.TestCase):
    def test_damage_in_mixed_word(self):
        ref = b'abcd'
        r = classify(ref, b'abce' + bytes([EOM[0]^1]) + EOM[1:])
        self.assertEqual((r['bad'], r['marker'], r['corrupt']), (1, 32, 1))
        self.assertTrue(r['exact_mixed'])
        self.assertFalse(r['payload_only'])

    def test_next_word_still_wrong(self):
        r = classify(b'abcd', b'abce' + EOM[:3] + bytes([EOM[3]^1]))
        self.assertFalse(r['mixed'])

    def test_never_invent_missing_bits(self):
        for n in range(4):
            r = classify(b'a', b'a' + EOM[:n])
            self.assertEqual(r['marker'], n*8)
            self.assertFalse(r['mixed'])
        self.assertFalse(classify(b'abcd', b'ab')['exact_mixed'])
        with self.assertRaises(ValueError):
            errors(b'a', b'')

    def test_unaligned_first_marker(self):
        buf = (int.from_bytes(EOM, 'big') << 5).to_bytes(5, 'big') + EOM
        self.assertEqual(first_marker(buf), 3)
        self.assertFalse(classify(buf[:5], buf)['mixed'])

    def test_payload_damage_alone(self):
        r = classify(b'abcde', b'abcdp' + EOM + bytes(1))
        self.assertTrue(r['payload_only'])
        self.assertTrue(r['exact_mixed'])
        self.assertEqual(r['corrupt'], 0)
