# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import id03 as d


class ID03(unittest.TestCase):
    def setUp(self):
        x = d.c.parse('0 0 1 3840 1 3 2 7 231 1 0 -1 0 3 1 10752 nine-fixed -')
        self.a = d.Obs(10876, 100, 100, 0, 0, 0, 0, 0, 1, 10876., 1, 0, x)
        self.b = self.a._replace(wait=1, track=0, skip=1, r=x._replace(attempt=0))

    def test_wait(self):
        a, b = self.a, self.b
        self.assertEqual(d.compare('three', 'last', b'A', a, b)['avoided'], 1)
        for changed in (b._replace(track=1), b._replace(need=0),
                        b._replace(r=b.r._replace(raw=232)), b._replace(wait=0),
                        b._replace(r=b.r._replace(got=b'A')), b._replace(last=10875.)):
            with self.assertRaises(ValueError):
                d.compare('three', 'last', b'A', a, changed)
        with self.assertRaises(ValueError):
            d.compare('three', 'last', b'A', a, a)

    def test_supported(self):
        x = self.a._replace(size=10896, last=10895.)
        self.assertFalse(d.compare('three', 'past', b'A', x, x)['avoided'])
        with self.assertRaises(ValueError):
            d.compare('three', 'past', b'A', x, self.b._replace(size=x.size, last=x.last))

    def test_split(self):
        r = self.a.r._replace(eom=1, got=b'A', end=8, blocks=1)
        a = self.a._replace(r=r, size=28000, track=2, tracks=1, emitted=1, need=0)
        b = a._replace(track=1, tracks=0, waits=1, wait=1)
        self.assertEqual(d.compare('three', 'stream', b'A', a, b)['stream_exact'], 1)
        for other in (b._replace(early=1), b._replace(emitted=2), b._replace(waits=0),
                      b._replace(r=r._replace(end=9)), b._replace(r=r._replace(got=b'B'))):
            with self.assertRaises(ValueError):
                d.compare('three', 'stream', b'A', a, other)
        with self.assertRaises(ValueError):
            d.compare('three', 'stream', b'B', a, b)

    def test_roster(self):
        rows = list(d.roster())
        self.assertEqual(len(set((n, mode) for n, mode, _ in rows)), 24)
        self.assertEqual(sum(order == '01' for _, _, order in rows), 12)
