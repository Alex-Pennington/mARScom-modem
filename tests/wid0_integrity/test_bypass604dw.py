# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from bypass604dw import gaps


class TestGaps(TestCase):
    def test_tie_and_strict(self):
        rows = [(1, 0, .5, .5, [0]), (1, 1, .25, .5, [1]), (2, 0, .75, .25, [0])]
        self.assertEqual(gaps(rows), [(.25, 0), (-.25, 2)])

    def test_require_error(self):
        with self.assertRaises(ValueError):
            gaps([(1, 0, .5, .5, [0])])
