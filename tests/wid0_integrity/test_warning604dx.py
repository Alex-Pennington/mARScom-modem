# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from warning604dx import warnings


class TestWarnings(TestCase):
    def test_disagreement(self):
        self.assertEqual(warnings(2, 2, 2), (False, False))
        self.assertEqual(warnings(2, 1, 2), (True, False))
        self.assertEqual(warnings(1, 3, 2), (True, True))
        self.assertEqual(warnings(3, 3, 2), (True, True))
