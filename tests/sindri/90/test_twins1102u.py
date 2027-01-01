# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import twins1102u as u


def rows():
    for block, bits in u.t.CASES:
        result = [u.q.OPEN, 0, False]
        x = dict(screened=result, whole=result, raw=result, cpu=1, single=None, pair=None,
                 windows=[dict(supported=True, power=.995) for _ in range(4)])
        yield dict(block=block, bits=bits, baseline=x)


class Contrast(unittest.TestCase):
    def test_strict_boundary(self):
        data = list(rows())
        x = data[4]['baseline']
        self.assertEqual(data[4]['bits'], (342, 345))
        x['raw'][1] = 90 + 342//8
        self.assertEqual(u.audit(data)['partial'], 0)
        x['raw'][1] += 1
        self.assertEqual(u.audit(data)['partial'], 1)
        self.assertEqual(u.audit(data)['false'], 0)

    def test_corruption(self):
        data = list(rows())
        for broken in [data[:-1], data[::-1], data[:1]*8]:
            with self.assertRaises(ValueError):
                u.audit(broken)
        data[1]['baseline']['whole'] = list(u.s.BASE)
        with self.assertRaises(ValueError):
            u.audit(data)

    def test_localization(self):
        x = next(rows())['baseline']
        x['windows'][3]['supported'] = False
        self.assertEqual(u.failed(x), {3})
        self.assertEqual(len(set(n for g in u.GROUPS for n in g)), 12)
