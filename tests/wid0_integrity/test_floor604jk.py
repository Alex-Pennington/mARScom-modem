# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import floor604jk as f


class Floor(TestCase):
    def test_forced(self):
        a = [int(x) for x in f.e.cube.signs([0])[0]]
        self.assertEqual(f.classify(0, a, a, 0), ('forced', []))

    def test_direct(self):
        a = [int(x) for x in f.e.cube.signs([0])[0]]
        b = [int(x) for x in f.e.cube.signs([1])[0]]
        self.assertEqual(f.classify(0, a, b, 1)[0], 'direct')

    def test_degenerate_and_incomplete(self):
        self.assertEqual(f.classify(0, [0]*80, [0]*80, 0)[0], 'open')
        with self.assertRaises(ValueError):
            f.check([])
