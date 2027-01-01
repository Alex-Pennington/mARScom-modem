# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import cw45 as c


class SplitEnd(unittest.TestCase):
    def test_draws(self):
        a = b'abcdefghijklmn'
        self.assertEqual(c.common([1., -2.], [2., -4.], a+b'x', a), 2.)
        for other, msg in [([2., -4.], a[::-1]), ([1., -4.], a),
                           ([-1., 2.], a), ([1.], a)]:
            with self.assertRaises(ValueError):
                c.common([1., -2.], other, a+b'x', msg)

    def test_contrast(self):
        rows = {(i, m): 'EE' for i in (0, 1) for m in c.SIGNALS}
        rows[1, 'combined'] = 'MM'
        self.assertFalse(c.contrast(rows))
        for pair in ('WM', 'ME'):
            rows[0, 'combined'] = pair
            self.assertTrue(c.contrast(rows))
        for k in rows:
            self.assertFalse(c.contrast({**rows, k: 'WW'}))
        del rows[1, 'dip']
        with self.assertRaises(ValueError):
            c.contrast(rows)

    def test_samples(self):
        w = {m: [1.]*31232 for m in c.SIGNALS}
        w.update(null=[0.]*31232, nullcw=[0.]*31232)
        for i in range(13952, 24192):
            w['nullcw'][i] = .5
            w['third'][i] += .5
            edge = max(0., min(1., (i-19072)/96., (24191-i)/96.))
            w['dip'][i] += (10**(-.4)-1)*edge
            w['combined'][i] = w['dip'][i]+.5
        c.verify_samples(w)
        for k, i in [('third', 13900), ('combined', 24000), ('nullcw', 18900),
                     ('dip', 20000), ('dual', 24192)]:
            old = w[k][i]
            w[k][i] += .1
            with self.assertRaises(ValueError):
                c.verify_samples(w)
            w[k][i] = old
