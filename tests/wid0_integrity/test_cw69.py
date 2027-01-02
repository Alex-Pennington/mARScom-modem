# SPDX-License-Identifier: GPL-3.0-or-later
"""CW69 fixtures exercise the design without decoding or reading private data."""
import unittest

import cw68_transfer
import cw69
import cw69_fade
from cw69_contrast import changes
from cw69_audit import classify


class SeparateSweeps(unittest.TestCase):
    def test_pairing(self):
        pairs = list(cw69.roster())
        self.assertEqual(len(pairs), 44)
        self.assertEqual(len({(n, m) for n, m, _ in pairs}), 44)
        prior = {n for n, _, _ in cw68_transfer.roster()}
        self.assertFalse(prior & {n for n, _, _ in pairs})
        for (n, m, arm), (p, mode, order) in zip(pairs[::2], pairs[1::2]):
            self.assertEqual((n+1, m, arm), (p, mode, 1-order))

    def test_restart_and_cross_leak(self):
        a, b, c = cw69.A, cw69.B, cw69.C
        zero = [0.]*31232
        both = zero[:]
        both[a:c] = [cw69.template(i) for i in range(a, c)]
        self.assertEqual(both[b-1:b+1], [0., 0.])
        w = dict(null=zero, nullcw=both, dip=zero, partial=both[:26752],
                 second=both[:b]+zero[b:], third=zero[:b]+both[b:], combined=both)
        for m in ('nullcw', 'partial', 'second', 'third', 'combined'):
            cw69.samples(w, m)
        w['second'][b+4] += .01
        with self.assertRaises(ValueError):
            cw69.samples(w, 'second')
        w['partial'][-1] = .1
        with self.assertRaises(ValueError):
            cw69.samples(w, 'combined')

    def test_independent_fades(self):
        self.assertFalse(set(cw69.DRAWS) & set(cw69_fade.DRAWS))
        z = [.5]*31232
        a = [1.5]*31232
        y = a[:]
        for k, depth in ((13952, .2), (19072, .4)):
            for j in range(5120):
                g = min(96, j, 5119-j)/96.
                y[k+j] = .5+(1-g)+g*10**(-depth)
        w = dict(null=z, dual=a, dip=y)
        cw69_fade.samples(w, 'dip')
        for i in (13951, 14058, 19071, 19072, 20500, 24192):
            saved = y[i]
            y[i] *= .8
            with self.assertRaises(ValueError):
                cw69_fade.samples(w, 'dip')
            y[i] = saved

    def test_activity_is_paired_by_center(self):
        a = ['256 5120 4 0']
        b = ['256 5120 8 1']
        self.assertEqual(changes(a, b, 8832, 256), 1)
        for l, r, start in ((a, b, 8831), (b, a, 8832), (a, ['256 5248 4 1'], 8832)):
            with self.assertRaises(ValueError):
                changes(l, r, start, 256)

    def test_absent_sweep(self):
        zero = [0.]*31232
        with self.assertRaises(ValueError):
            cw69.samples(dict(null=zero, nullcw=zero), 'nullcw')

    def test_copy_requires_joint_damage_and_two_completed_views(self):
        for n in (14, 15):
            msg = bytes(n)
            bad = bytes(5)+b'x'+bytes(n-7)+b'y'
            copy = bad[:-1]+b'\0'
            self.assertEqual(classify(msg, bad, [copy]*2)['inherited'], 1)
            self.assertEqual(classify(msg, bad, [msg]*2)['true_repair'], 1)
            for views in ([copy], [copy, copy[:-1]], [msg, copy], [bad]*2):
                self.assertEqual(classify(msg, bad, views)['inherited'], 0)
            self.assertFalse(classify(msg, copy, [copy]*2)['joint'])

    def test_damage_by_word(self):
        for n in (14, 15):
            bad = bytearray(n)
            bad[9], bad[10], bad[-1] = 1, 3, 4
            self.assertEqual(cw69.damage(bytes(n), bad), (0, 1, 3))
        with self.assertRaises(ValueError):
            cw69.damage(bytes(14), bytes(15))


if __name__ == '__main__':
    unittest.main()
