# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from transfer604ec import classify


class TestTransfer(TestCase):
    def test_counts(self):
        self.assertEqual(classify(True, False, False, True), 'loss')
        self.assertEqual(classify(False, True, False, True), 'repair')
        self.assertEqual(classify(False, False, False, False), 'absent changed')
        self.assertEqual(classify(False, False, True, True), 'ranking same')
        with self.assertRaises(AssertionError):
            classify(False, True, False, False)


class TestScale(TestCase):
    def test_big(self):
        from neighbor604eb import np, scaled
        x = np.array([-120000., 90905.25, -1211.])
        np.testing.assert_array_equal(scaled(x), x/16)
        np.testing.assert_array_equal(scaled(x/1024), x/1024)
