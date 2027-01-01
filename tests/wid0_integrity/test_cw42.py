# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import cw42 as c


class Depth(unittest.TestCase):
    def test_direction(self):
        r = {k: 'EE' for k in c.SIGNALS}
        self.assertFalse(c.contrast(r))
        r.update(both7='WM', combined='ME')
        self.assertTrue(c.contrast(r))
        self.assertFalse(c.contrast(dict(r, both7='ME', combined='WM')))
        for key in c.SIGNALS:
            self.assertFalse(c.contrast(dict(r, **{key: 'MM'})))
        del r['dip7']
        with self.assertRaises(ValueError):
            c.contrast(r)

    def test_controls(self):
        self.assertEqual(len(set(c.MODES)), 11)
        self.assertEqual(len(set(sum(c.GROUPS, ()))), 4)
        self.assertGreater(min(sum(c.GROUPS, ())), 26137304)
        w = {'null': [0.]*31232}
        for k,j,db in [('dual','third',0),('dip7','both7',7),('dip','combined',8)]:
            b = w[k] = [1.]*31232
            for i in range(19072,24192):
                b[i] += (10**(-db/20)-1)*min(1.,(i-19072)/96.,(24191-i)/96.)
            w[j] = [v+int(13952 <= i < 24192) for i,v in enumerate(b)]
        w['nullcw'] = [v-1 for v in w['third']]
        c.verify_samples(w)
        for k, i in [('nullcw', 112), ('both7', 24222), ('combined', 20500), ('dip', 19094)]:
            saved = w[k][i]
            w[k][i] += 1.e-5
            with self.assertRaises(ValueError):
                c.verify_samples(w)
            w[k][i] = saved
