# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic fixtures only. No receiver calls."""
import unittest

import cw69
import cw69_fade
import cw70
import cw70_audit


class DepthControls(unittest.TestCase):
    def test_roster(self):
        pairs = list(cw70.roster())
        self.assertEqual(64, len(pairs))
        self.assertEqual(64, len({(n, m) for n, m, _ in pairs}))
        self.assertFalse(set(cw70.DRAWS) & set(cw69.DRAWS+cw69_fade.DRAWS))
        for (n, m, a), (p, label, b) in zip(pairs[::2], pairs[1::2]):
            self.assertEqual((n+1, m, a), (p, label, 1-b))
        for i, (n, m, a) in enumerate(pairs):
            if m.endswith('7'):
                self.assertEqual(pairs[i-2], (n, m[:-1]+'8', 1-a))

    def test_recount_prefix(self):
        names = [f'{n}-{m}' for n, m, _ in cw70.roster()]
        for k in (1, 25, 32, 64):
            self.assertEqual(cw70_audit.archive_order(set(names[:k])),
                             list(cw70.roster())[:k])
        with self.assertRaises(ValueError):
            cw70_audit.archive_order(set(names[1:]))
        with self.assertRaises(ValueError):
            cw70_audit.archive_order(set())

    def test_native_event(self):
        for old, new, joint, expected in (('MMMM', 'WMMM', 1, 1), ('EEEE', 'WMMM', 1, 0),
                                          ('MMMM', 'WMMM', 0, 0), ('MEEE', 'EEEE', 0, 0)):
            seen = {}
            self.assertFalse(cw70.contrast(seen, 'combined8', old, False))
            t = cw70.contrast(seen, 'combined7', new, joint)
            self.assertEqual(t['admitted_joint'], expected)
            with self.assertRaises(ValueError):
                cw70.contrast(seen, 'combined7', new, joint)

    def test_depth_and_leakage(self):
        z, a = [.25]*31232, [1.25]*31232
        w = dict(null=z, dual=a, clean=a, cut=a[:24192], other=a, nullcw=z[:])
        for off in range(13952, 24192):
            w['nullcw'][off] += .5*cw69.template(off)
        cw70.samples(w, 'nullcw')
        for depth in (8, 7):
            y = a[:]
            d = str(depth)
            for start, db in ((13952, 6), (19072, depth)):
                for i in range(5120):
                    g = min(96, i, 5119-i)/96.
                    y[start+i] = .25+(1-g)+g*10**(-db/20.)
            w['dip'+d] = y
            full = [x+b-.25 for x, b in zip(y, w['nullcw'])]
            w['partial'+d] = full[:26752]
            w['second'+d] = full[:19072]+y[19072:]
            w['third'+d] = y[:19072]+full[19072:]
            w['combined'+d] = full
        for name in cw70.ORDER[6:]:
            cw70.samples(w, name)
        cw70_audit.depth(w["combined8"], w["combined7"], a, z)
        with self.assertRaises(ValueError):
            cw70_audit.depth(w["combined7"], w["combined8"], a, z)
        for key, i in (('dip8', 14100), ('dip7', 20220), ('partial7', 19080),
                       ('third7', 18100), ('second7', 20100), ('combined7', 24192)):
            w[key][i] += .001
            with self.assertRaises(ValueError):
                cw70.samples(w, key)
            w[key][i] -= .001


if __name__ == '__main__':
    unittest.main()
