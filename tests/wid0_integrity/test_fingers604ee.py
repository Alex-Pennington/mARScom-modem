# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from fingers604ee import products, compare, np


class TestFingers(TestCase):
    def test_components(self):
        z = np.ones((1,40,2), complex)
        z[:, :, 0] = 0
        z[0, 3, 0] = 9j
        np.testing.assert_array_equal(products(z)[0], np.tile([0., 1.], (40,1)))

    def test_tie(self):
        self.assertEqual(compare(np.array([2., 0., -1.])), (2, 1, -2.))
