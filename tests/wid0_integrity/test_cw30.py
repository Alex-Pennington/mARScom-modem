# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
import unittest
import cw30 as d


class CW30(unittest.TestCase):
    def test_split(self):
        a, b = [set(d.roster(i)) for i in range(2)]
        self.assertEqual([len(s) for s in (a, b, a|b)], [24, 24, 48])
        for i in range(2):
            self.assertFalse((a|b) & set(d.cw28.roster(i)))

    def test_do_not_pool(self):
        rows = {n: {m: Counter(actual_EE=1) for m in d.MODES} for n in [1, 2]}
        rows[1]['briefdip'] = Counter(actual_ME=1)
        rows[2]['combined'] = Counter(actual_ME=1)
        rows[2]['third'] = Counter(actual_WW=1)
        t = d.summarize(rows)
        self.assertEqual((t['short_ME'], t['primary_ME'], t['matched_gains']), (1, 1, 0))
        rows[2]['third'] = Counter(actual_EE=1)
        self.assertEqual(d.summarize(rows)['matched_gains'], 1)
        del rows[1]['briefnoise']
        with self.assertRaises(ValueError):
            d.summarize(rows)

    def test_duration(self):
        a, z = [1.0]*31232, [0.0]*31232
        b = a.copy()
        for i in range(19072, 24192):
            b[i] += (10**(-.4)-1)*min(1., (i-19072)/96., (24191-i)/96.)
        w = {'dual': a, 'dip': b, 'null': z}
        for short, base in zip(('brief', 'briefdip', 'briefnoise'), (a, b, z)):
            for key, hi in [(short, 24192), (d.SHORT[short], 29312)]:
                w[key] = base.copy()
                for i in range(19072, hi):
                    w[key][i] += 2.
        d.verify_inputs(w)
        for k, i in [('combined', 24192), ('brief', 18000), ('nullcw', 29500)]:
            w[k][i] += .1
            with self.assertRaises(ValueError):
                d.verify_inputs(w)
            w[k][i] -= .1
