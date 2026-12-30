# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from fade604ey import compare, power, np


class WindowChecks(TestCase):
    def test_power(self):
        np.testing.assert_allclose(power(np.array([1.,-1.,.1,.1]),[0,2,4]),[0,-20])

    def test_equal_error_count_different_words(self):
        self.assertEqual(compare('8'+'0'*19, '4'+'0'*19), [2,0])
