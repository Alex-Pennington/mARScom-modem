# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from compete604id import effect, support, hz


class Compete(unittest.TestCase):
    def test_gap_ties_and_abstention(self):
        self.assertFalse(any(support(0, [0], [(2, 2, 2, 2)])))
        self.assertFalse(any(support(None, [], [])))
        self.assertEqual(support(0, [0, 1], [(2, 3, 1e-8, 2), (1, 1, 0, 3)]),
                         (True, False, False))
        self.assertEqual(support(0, [0, 1], [(2, 3, 2, 2), (1, 1, 0, 1)]),
                         (True, True, True))
        with self.assertRaises(ValueError):
            support(0, [0, 0], [(1, 2, 3, 4)]*2)

    def test_message_failures(self):
        exact = b'ab' + hz.EOM
        wrong = b'xy' + hz.EOM
        partial = b'ay' + hz.EOM
        self.assertEqual(effect(wrong, partial, b'ab', 1), 'changed wrong')
        self.assertEqual(effect(exact, partial, b'ab', 1), 'lost exact')
        self.assertEqual(effect(wrong, exact, b'ab', 1), 'corrected')
        self.assertEqual(effect(b'xy', exact, b'ab', 0), 'fragment')
        self.assertEqual(effect(exact, exact[:-1], b'ab', 1), 'endpoint')
