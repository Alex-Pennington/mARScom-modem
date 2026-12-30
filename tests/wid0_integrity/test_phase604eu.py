# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from phase604eu import choose, coherent, project, np


class TestPhase(TestCase):
    def test_tie_and_phase(self):
        labels = np.zeros(40, int)
        used = np.ones((40, 1), bool)

        def trial(z):
            return z, used, labels, project(coherent(z, used, labels))
        aligned = np.ones((40, 1, 4), complex)
        rotated = aligned * (-1.)**np.arange(40)[:, None, None]
        self.assertEqual(choose([trial(aligned), trial(aligned)])[0], 0)
        self.assertEqual(choose([trial(rotated), trial(aligned)])[0], 1)
        self.assertEqual(choose([trial(aligned), trial(rotated)])[0], 0)

    def test_mask_mismatch(self):
        c, u, l = np.ones((40, 1, 4), complex), np.ones((40, 1), bool), np.zeros(40, int)
        with self.assertRaises(AssertionError):
            choose([(c, u, l, None), (c, ~u, l, None)])
