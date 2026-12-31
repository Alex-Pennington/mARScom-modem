# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
from unittest import TestCase

import seven604ke as x


class Sevens(TestCase):
    def setUp(self):
        self.a, self.b = tuple(range(7)), tuple(range(1, 8))
        self.need = Counter({self.a: 2, self.b: 1})
        self.rows = [((k, 11, v), 'excluded', ()) for k in self.need for v in (1, 2)]

    def test_distinct_paths(self):
        self.assertEqual(x.missing([(self.a, 8, 1), (self.a, 8, 2),
                                    (self.a, 9, 1), (self.b, 8, 1)]), self.need)

    def test_one_spare_per_group(self):
        self.assertEqual(x.replace(self.need, {8, 9}, 11, [1, 2], self.rows), {self.a: 1})
        self.rows[1] = ((self.a, 11, 2), 'witness', ())
        self.assertEqual(x.replace(self.need, {8, 9}, 11, [1, 2], self.rows), {self.a: 2})

    def test_gaps_and_reuse(self):
        for rows in [self.rows[:-1], self.rows[1:]+self.rows[1:2],
                     self.rows[1:]+[(self.rows[0][0], 'open', ())]]:
            with self.assertRaises(ValueError):
                x.replace(self.need, {8}, 11, [1, 2], rows)
        for path in (1, 8):
            with self.assertRaisesRegex(ValueError, 'invalid spare'):
                x.replace(self.need, {8}, path, [1, 2], self.rows)

    def test_tie_boundary(self):
        counts = {i: (n, 0) for i, n in zip(x.TARGETS+x.SPARES,
                                            (1, 5, 6, 8, 11, 21, 25, 42, 47, 53), strict=True)}
        x.verify_margins(counts)
        for values in [(1, 1), (0, 0)]:
            with self.assertRaises(ValueError):
                x.verify_margins({**counts, 366: values})
