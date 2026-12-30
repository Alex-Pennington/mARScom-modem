# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from silent604dy import np, counts


class TestCounts(TestCase):
    def test_multiple_flags_on_one_message(self):
        a = np.array([[True, False, False], [False, True, False]])
        b = np.array([[False, True, True], [False, True, False]])
        self.assertEqual(counts(np.vstack([a, b])), [(1, 0, 3, 3), (1, 0, 3, 1)])
        self.assertEqual(counts(np.array([a.any(0), b.any(0)])),
                         [(1, 1, 1, 1), (1, 0, 1, 1)])
