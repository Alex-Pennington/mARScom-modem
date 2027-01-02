# SPDX-License-Identifier: GPL-3.0-or-later
"""CW69 fixtures exercise the design without decoding or reading private data."""
import unittest

import cw68_transfer
import cw69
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
