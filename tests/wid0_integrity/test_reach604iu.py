# SPDX-License-Identifier: GPL-3.0-or-later
from itertools import product
from unittest import TestCase

import numpy as np

from reach604iu import extreme, witnesses


class Reach(TestCase):
    def test_extrema_match_all_vertices(self):
        a = np.array([[5, -3, 0, 7]])
        b = np.array([[-1, 2, 4, 7]])
        mask = np.array([1, -1, -1, 1])
        good = extreme(mask, a, b, True)[0]
        bad = extreme(mask, a, b, False)[0]
        vertices = np.array(list(product(*zip(a[0], b[0]))))
        for rival in product((-1, 1), repeat=4):
            d = mask-np.asarray(rival)
            self.assertEqual(good @ d, max(vertices @ d))
            self.assertEqual(bad @ d, min(vertices @ d))

    def test_fallback_is_conditional(self):
        a = [(2, 1), (3, 1), (4, 1), (5, 1)]
        b = [(1, 1), (1, 1), (2, 1), (2, 1)]
        self.assertEqual(witnesses(1, a, b), (2, 1))
        with self.assertRaises(ValueError):
            witnesses(1, a, b[:-1])
        with self.assertRaises(ValueError):
            witnesses(1, a, b[:3]+[(2, 2)])
        with self.assertRaises(ValueError):
            witnesses(4, a, b)


class Encoder(TestCase):
    def test_checked(self):
        import reach604iu as r
        from unittest.mock import patch
        values = [int(x) for x in r.signs([0x63982ab1b1])[0]]
        self.assertEqual(r.checked(values), (0x63982ab1b1, 1))
        with patch.object(r.vote, 'closed', return_value=(79, 0x63982ab1b1, 1)):
            with self.assertRaises(ValueError):
                r.checked(values)
