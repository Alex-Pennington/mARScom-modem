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

    def test_truncated_alternative_is_open(self):
        from unittest.mock import patch
        a = [int(x) for x in f.e.cube.signs([0])[0]]
        b = [int(x) for x in f.e.cube.signs([1])[0]]
        with patch.object(f.e, 'above', return_value=([(80, 1)], False)):
            self.assertEqual(f.classify(0, a, b, 0)[0], 'open')

    def test_equality_rejected(self):
        rows = [(i, 0, 'direct', [(1, -1)]) for i in range(175)]
        rows[0] = (0, 0, 'alternative', [(2, 0), (1, -1)])
        with self.assertRaisesRegex(ValueError, 'paired equality'):
            f.check(rows)
