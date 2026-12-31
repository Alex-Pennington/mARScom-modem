# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import numpy as np
import local1102p as p
import scalar1102p as s
from test_visible1102n import fixture


class Local(unittest.TestCase):
    def test_support(self):
        rc = fixture()
        order = p.positions(rc)
        compact = {i: tuple(j//40*20+j%40 for j in a if j < 1360)
                   for i, a in order.items() if max(a) >= 1360}
        self.assertEqual(s.EVENTS, compact)
        self.assertEqual(p.LIMIT, s.LIMIT)

    def test_equivalence(self):
        rc = type('Receiver', (), {})()
        rc.__dict__.update(vars(fixture()))
        rc.PSK8 = np.exp(1j*np.pi/4*np.arange(8))
        rng = np.random.default_rng(11026999)
        rc.SCR = rng.integers(0, 8, size=160)
        scr = np.tile(rc.SCR, 36).reshape(144, 40)
        for block, i in ((-1, -1), (0, 258), (1, 335), (2, 336), (3, 24)):
            labels = scr.copy()
            labels[:, :20] = (labels[:, :20]+4*rng.integers(0, 2, size=(144, 20))) % 8
            y = rc.PSK8[labels] + .22*(rng.standard_normal(labels.shape) +
                                       1j*rng.standard_normal(labels.shape))
            if i >= 0:
                for j in s.EVENTS[i]:
                    y[block*36+j//20, j%20] *= -1
            obs = dict(r=y, tsym=labels)
            peak = p.strongest(rc, obs)
            ok, alt = s.screen(True, (y*np.conj(rc.PSK8[labels])).tolist())
            self.assertAlmostEqual(alt[0], peak[0], places=9)
            self.assertEqual(ok, i < 0)
            if i >= 0:
                self.assertEqual(alt[1:], (block, i))
                self.assertEqual(peak[1:], (block, i))

    def test_transition(self):
        self.assertEqual(s.screen(False, []), (False, None))
        self.assertEqual(p.apply((p.OPEN, 89, False), None), (p.OPEN, 89, False))
        self.assertEqual(p.apply((p.OK, 180, True), (p.LIMIT, 2, 24)), (p.OPEN, 0, False))
        for bad in ([], [[float('nan')]*40]*144):
            with self.assertRaises(ValueError):
                s.screen(True, bad)

    def test_incomplete(self):
        with self.assertRaises(ValueError):
            p.audit([], [p.BASE[0]])
