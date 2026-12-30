# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from consensus604dv import np, decide


class TestAgreement(TestCase):
    def test_agreement(self):
        values = np.array([[0.]*10, [1.]*10])
        self.assertEqual(decide([3, 5], values, 3)[-1], 5)
        self.assertEqual(decide([3, 5], values*1e-9, 3)[-1], 3)

    def test_disagree(self):
        values = np.array([[1., 0.]+[.5]*8, [0., 1.]+[0.]*8])
        self.assertEqual(decide([3, 5], values, 3)[0], [5, 3])
        self.assertEqual(decide([3, 5], values, 3)[-1], 3)
        self.assertEqual(decide([3, 5], values, 5)[-1], 5)
