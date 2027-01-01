# SPDX-License-Identifier: GPL-3.0-or-later
from dataclasses import replace
import unittest

import cw43 as c


class Onset(unittest.TestCase):
    def test_contrast(self):
        exact = c.Result('EE', False, False, 0, (), False)
        mid = c.Result('ME', True, True, 8, (0, 0), True)
        rows = dict.fromkeys(c.TWINS, exact)
        rows.update(combined=c.Result('MM', False, True, 8, (0, 2), False), middip=mid,
                    briefdip=replace(mid, pair='MM', active=False))
        self.assertTrue(c.contrast(rows))
        for name in c.SIGNALS:
            self.assertFalse(c.contrast(dict(rows, **{name: replace(rows[name], pair='WM')})))
        for name, diff in [('combined', dict(changed=(2, 0))), ('combined', dict(changed=())),
                           ('combined', dict(active=False)), ('briefdip', dict(active=True)),
                           ('briefdip', dict(supported_views=False)), ('middip', dict(aligned=7)),
                           ('middip', dict(stable=False)), ('middip', dict(active=False))]:
            self.assertFalse(c.contrast(dict(rows, **{name: replace(rows[name], **diff)})))
        del rows['middle']
        with self.assertRaises(ValueError):
            c.contrast(rows)

    def test_samples(self):
        w = {'dual': [1.]*31232, 'dip': [1.]*31232, 'null': [0.]*31232}
        for i in range(19072, 24192):
            w['dip'][i] += (10**(-.4)-1)*min(1., (i-19072)/96., (24191-i)/96.)
        for start, names in [(13952, ('third', 'combined', 'nullcw')),
                             (16512, ('middle', 'middip', 'midnoise')),
                             (19072, ('brief', 'briefdip', 'briefnoise'))]:
            for k, base in zip(names, ('dual', 'dip', 'null'), strict=True):
                w[k] = w[base].copy()
                for i in range(start, 24192):
                    w[k][i] += min(1., (i-start)/96., (24191-i)/96.)
        c.verify_samples(w)
        for k, i in [('middle', 16500), ('midnoise', 16552), ('middip', 17000),
                     ('middle', 19200), ('middip', 24200), ('briefnoise', 21400)]:
            saved = w[k][i]
            w[k][i] += 1.e-6
            with self.assertRaises(ValueError):
                c.verify_samples(w)
            w[k][i] = saved
        del w['midnoise']
        with self.assertRaises(ValueError):
            c.verify_samples(w)
