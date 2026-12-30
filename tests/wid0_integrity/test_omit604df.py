# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from omit604df import gaps, np


class TestOmit(unittest.TestCase):
    def test_reselect_offset(self):
        energy = np.array([[5., 5.], [4., 2.]])
        pairs = np.array([[[5., 0.], [0., 1.]], [[3., 1.], [4., 0.]]])
        full, delta = gaps(pairs, energy)
        np.testing.assert_allclose(full, [[5/9, 1/7], [7/9, 1/7]])
        np.testing.assert_allclose(delta, [.5, -.4])

    def test_direct_sums(self):
        rng = np.random.default_rng(604)
        e = rng.uniform(.1, 5, (26, 3))
        m = e*rng.random((2, 26, 3))
        _, delta = gaps(m, e)
        for i in range(26):
            k = np.arange(26) != i
            q = (m[:, k].sum(1)/e[k].sum(0)).max(1)
            self.assertAlmostEqual(q[1]-q[0], delta[i])

    def test_unchanged_is_not_a_veto(self):
        from omit604df import collect
        log = ['Trace 1 42 0 18 18 18', 'Ranked 1 42 18 18 18',
               'Energy604 1 42 5 96 192 1 1 1 1 1 1',
               'Align604 1 42 18 0x1p-1 0x1p-1 0x1p-1']
        words, _, _, _, diff = collect(log, np.full(6, .5), 0, 1)
        self.assertEqual(words, (18, 18))
        np.testing.assert_array_equal(diff, [0., 0.])
