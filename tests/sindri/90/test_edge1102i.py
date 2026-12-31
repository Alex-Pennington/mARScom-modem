# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import edge1102i as e


class BlockEdge(TestCase):
    def test_transition(self):
        self.assertLess(e.ideal(8)[1], 15)
        self.assertGreater(e.ideal(7)[1], 15)
        self.assertAlmostEqual(e.ideal(8)[2], 6.23832, places=4)
        for x in (0, 20):
            with self.assertRaises(ValueError):
                e.ideal(x)

    def test_isolation(self):
        self.assertEqual(len(set(e.LENGTHS+e.LOCAL+e.HELD)), 6)
        with self.assertRaises(ValueError):
            e.isolate(None, None, 36, (3,))

    def test_incomplete_and_location(self):
        key = e.LENGTHS[0], False, 0, 10
        row = e.SUPPORT[0], (0, 1), (1,), 6.24, ('real', 0, 1)
        with self.assertRaisesRegex(ValueError, 'different symbol'):
            e.verify([(key, (row[0], row[1], (0,), *row[3:]))], [])
        with self.assertRaisesRegex(ValueError, 'missing pair'):
            e.verify([(key, row)], [])
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            e.verify([(key, row)]*2, [])
