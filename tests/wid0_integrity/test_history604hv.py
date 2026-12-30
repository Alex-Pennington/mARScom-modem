# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from history604hv import PANEL, difference
from controls604ht import CASES, SELECTED


class History(unittest.TestCase):
    def test_disjoint(self):
        self.assertEqual(len({c[0] for c in PANEL}), 8)
        earlier = {int(c[0].split('-')[1]) for c in PANEL}
        self.assertFalse(earlier.intersection({c[0] for c in CASES+SELECTED} |
                                             set(range(40126401, 40126449))))

    def test_cleaner_fragment_still_vetoes(self):
        state = [1, 1, 0, -1, 1]
        ref = bytes(12)
        a = (state, b'\x01' + bytes(4))
        b = (state, bytes(5))
        self.assertEqual(difference(ref, a, b), ([1, 0], [0], True))
        self.assertEqual(difference(ref, b, b), ([0, 0], [], False))
        self.assertRaises(ValueError, difference, ref, a, (state, bytes(10)))
        self.assertRaises(ValueError, difference, ref, a, ([1, 1, 1, 40, 2], bytes(5)))

    def test_equal_counts_do_not_establish_parity(self):
        state = [1, 1, 0, -1, 2]
        a = (state, bytes(9)+b'\x01')
        b = (state, bytes(9)+b'\x02')
        self.assertEqual(difference(bytes(12), a, b), ([1, 1], [1], True))
