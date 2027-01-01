# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import numpy as np

import tail1102v as v


class Tail(unittest.TestCase):
    def test_preserved_prefix_and_scale(self):
        clean = np.arange(720) + 1j
        flat = clean + 2.0 - 4j
        for block in (0, 1):
            k = 36*(block+1)*5
            x = v.taper(clean, flat, 5, block)
            self.assertEqual(x[:k+1].tobytes(), flat[:k+1].tobytes())
            self.assertFalse(x.flags.writeable)
            np.testing.assert_array_equal(x[k+5:]-clean[k+5:], np.full(len(x)-k-5, 1-2j))
            np.testing.assert_allclose(x[k:k+5]-clean[k:k+5], (2-4j)*(1-np.arange(5)/10))
        with self.assertRaises(ValueError):
            v.taper(flat, flat, 5, 0)
        with self.assertRaises(ValueError):
            v.taper(clean, flat, 5, 2)

    def test_selected_vs_unseen(self):
        self.assertEqual(v.ERRORS, ((0, (0, 3)), (1, (342, 345))))
        self.assertEqual(len({n for group in v.GROUPS for n in group}), 10)
        self.assertEqual(set(v.REFERENCE), set(v.OLD))
        with self.assertRaises(ValueError):
            v.verify_observation(11034012, {-1: []})

    def test_failure_and_credit(self):
        w = dict(consistent=False, fit=True, far_d=2, need=2)
        x = dict(whole=v.s.BASE)
        y = dict(whole=(v.q.WRONG, 0, False), windows=[w]*4)
        runs = {-1: [x, y, y], 0: [x, y], 1: [x, y]}
        v.verify_observation(11036011, runs)
        for failure in (v.s.BASE, (v.q.OPEN, 89, False)):
            with self.assertRaises(ValueError):
                v.verify_observation(11036011, runs | {0: [x, dict(y, whole=failure)]})
