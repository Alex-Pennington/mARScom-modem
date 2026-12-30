# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from paired604dd import agree


class TestAgree(unittest.TestCase):
    def test_both_change(self):
        self.assertEqual(agree((1, 1), (2, 2)), (2, 2))
        self.assertEqual(agree((1, 2), (2, 2)), (1, 2))

    def test_identity_required(self):
        self.assertEqual(agree((0, 0), (1, 2)), (0, 0))
        self.assertEqual(agree((0, 0), (0, 1)), (0, 0))
