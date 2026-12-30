# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from lagtransfer604ek import eligible, np, WEIGHTS


class TestLagTransfer(TestCase):
    def test_masks(self):
        for pair, allowed in [([5, 7], True), ([6, 7], True), ([7], False),
                              ([7, 8], False), ([5, 6, 7], False)]:
            u = np.zeros((40, 15), bool)
            u[np.arange(len(pair)), pair] = True
            self.assertEqual(eligible(u), allowed)

    def test_order(self):
        self.assertEqual(np.flatnonzero(WEIGHTS.ravel()).tolist(), [1, 2, 3, 6, 12])
        self.assertAlmostEqual(WEIGHTS.sum(), 16.)
