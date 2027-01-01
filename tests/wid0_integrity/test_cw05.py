# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import cw05 as c
import cw05_review as review


class Windows(unittest.TestCase):
    def setUp(self):
        self.x = c.parse('0 0 1 1944 0 0 1 7 16 0 0 -1 0 1 1 -1 nine-fixed -')
        self.y = c.parse('1 3 1 4248 1 0 1 7 17 1 1 8 1 2 1 8856 nine-fixed 41')
        self.z = self.y._replace(shift=2, lock=6552)

    def test_agreement(self):
        self.assertEqual(c.select(self.x, [self.y, self.z], 30000), 0)
        for delta in [dict(got=b'B'), dict(raw=19), dict(data=8881), dict(end=7),
                      dict(eom=0, end=-1), dict(wid=1, mask=0, attempt=0, got=b'', eom=0, end=-1)]:
            self.assertEqual(c.select(self.x, [self.y, self.z._replace(**delta)], 30000), -1)

    def test_guard(self):
        for rows in ([self.y], [self.y, self.y], [self.y, self.z._replace(lock=6617)],
                     [self.y, self.z._replace(mask=1)], [self.y._replace(shape='single-fixed'), self.z]):
            with self.assertRaises(ValueError):
                c.select(self.x, rows, 30000)
        for delta in (dict(ok=1), dict(wid=4), dict(acq=0), dict(attempt=1), dict(got=b'A')):
            self.assertFalse(c.eligible(self.x._replace(**delta)))

    def test_end(self):
        self.assertEqual(review.compare(self.y, b'A', 0), ('exact', 0))
        self.assertEqual(review.compare(self.y._replace(wid=1), b'B', 1), ('wrong', 2))
        self.assertEqual(review.compare(self.y._replace(end=7), b'A', 0)[0], 'other end')
        self.assertEqual(review.compare(self.x._replace(got=b'A'), b'A', 0)[0], 'missing')
        self.assertEqual(review.extent(b'A'+review.EOM, b'A'), (32, 0))
        self.assertEqual(review.extent(b'A', b'A'), (0, 0))

    def test_roster(self):
        groups = [list(c.roster(g)) for g in range(3)]
        self.assertEqual(list(map(len, groups)), [3, 21, 21])
        self.assertEqual(len(set(sum(groups, []))), 45)
        self.assertTrue({n for n, _ in groups[1]}.isdisjoint(n for n, _ in groups[2]))
