# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from neighbor604eb import np, predict


class TestNeighbors(TestCase):
    def test_isolated_sample(self):
        c = np.zeros((40, 2, 4), complex)
        c[5, 0, 0] = 100
        c[:, 1, :] = 1
        used = np.zeros((40,2), bool)
        used[1, 0] = True
        labels = np.zeros((1,40), int)
        self.assertEqual(predict(c, used, labels)[0], 0)
        used[2, 1] = True
        self.assertAlmostEqual(predict(c, used, labels)[0], 40)
