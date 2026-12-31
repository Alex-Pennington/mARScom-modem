# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import printed1102j as j


class Printed(TestCase):
    def test_edges(self):
        for lines, hard in zip(j.LENGTHS, [(0, 1, 8), (0, 1), (0, 1), (0,)], strict=True):
            self.assertEqual(j.locations(lines, True, False), (hard, hard[1:]))
            self.assertEqual(j.locations(lines, True, True), (hard, hard))
            self.assertEqual(j.locations(lines, False, False), ((), ()))
        with self.assertRaises(ValueError):
            j.locations(24, True, True)

    def test_record_coverage(self):
        rows = [((n, r, w), len(j.locations(n, w, r)[1]) < 2)
                for n in j.LENGTHS for r in (False, True) for w in (0, 1)]
        self.assertEqual(j.verify(rows), [8, 3, 1])
        for bad in [rows[1:], rows[:-1]+rows[:1], [(rows[0][0], False)]+rows[1:]]:
            with self.assertRaises(ValueError):
                j.verify(bad)
