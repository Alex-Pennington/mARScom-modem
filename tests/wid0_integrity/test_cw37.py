# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import cw37 as c


class MarkerControl(unittest.TestCase):
    def test_match(self):
        controls = {m: ('EE',) for m in ('dual', 'dip', 'third', 'brief')}
        rows = dict(controls, combined=('ME', b'a'*10, 2, True, True, 8),
                    briefdip=('MM', b'a'*10, 2, True, False, 8))
        self.assertTrue(c.contrast(rows))
        for i, x in enumerate(('EE', b'b'*10, 3, False, True, 7)):
            bad = list(rows['briefdip'])
            bad[i] = x
            self.assertFalse(c.contrast(dict(rows, briefdip=tuple(bad))))
        for mode in controls:
            self.assertFalse(c.contrast({**rows, mode: ('MM',)}))

    def test_window(self):
        waves = {m: [0.]*31232 for m in (*c.cw30.PRIMARY, *c.cw30.SHORT, 'null', 'nullcw')}
        for name in ('dual', 'third', 'brief'):
            waves[name][20000] = 1.
        for name in ('dip', 'combined', 'briefdip'):
            waves[name][20000] = 10**(-.4)
        for short, long in c.cw30.SHORT.items():
            waves[short][20100] = waves[long][20100] = .3
            waves[long][15000] = .2
        c.verify_inputs(waves)
        for index in (13951, 19000, 19168, 24192):
            waves['combined'][index] += .1
            with self.assertRaises(ValueError):
                c.verify_inputs(waves)
            waves['combined'][index] = 0.
