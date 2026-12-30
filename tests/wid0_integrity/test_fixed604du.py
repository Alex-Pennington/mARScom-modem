# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from fixed604du import limits, np, summary


class TestFixed(TestCase):
    def test_interval(self):
        a = np.array([-.25, .75, .3])
        b = np.array([.75, -.25, .3])
        self.assertEqual(limits(a, b, 0), (.25, .75))
        self.assertEqual(limits(a, a), (np.inf, -np.inf))

    def test_errors(self):
        self.assertEqual(summary(np.array([.1, -.1]), [2, 1, 6], 1), (2, -.1, 3))
