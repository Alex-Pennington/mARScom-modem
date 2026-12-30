# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from message604dl import verdict


class TestMessage(unittest.TestCase):
    def test_outcomes(self):
        def arm(s):
            return (1, 1, 1, 8, 1, s)
        for old, new, label in [('00', '00', 'same-exact'), ('01', '01', 'same-wrong'),
                                ('00', '01', 'loss'), ('01', '00', 'repair'),
                                ('ff', '01', 'changed-wrong'), ('ff', '', 'endpoint-change')]:
            self.assertEqual(verdict('00', arm(old), arm(new)), label)

    def test_endpoint_first(self):
        old = (1, 1, 1, 8, 1, '01')
        for i in range(5):
            new = list(old)
            new[i] = 0
            new[-1] = '00'
            self.assertEqual(verdict('00', old, tuple(new)), 'endpoint-change')
