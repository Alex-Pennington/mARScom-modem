# SPDX-License-Identifier: GPL-3.0-or-later
import math
import unittest
from types import SimpleNamespace

import numpy as np

import support1102s as s
import pair1102s as port


class Support(unittest.TestCase):
    def test_mapping(self):
        self.assertEqual(port.PAIRS, s.PAIRS)
        self.assertEqual(len(s.PAIRS), 16)
        self.assertEqual(len(s.combined((27, 28))), 10)
        self.assertEqual(s.combined((364, 364)), ())
        self.assertEqual(sum(j < 20 for j, m in s.gate.EVENTS[384]), 2)

    def test_port(self):
        rng = np.random.default_rng(11032999)
        rc = SimpleNamespace(PSK8=np.exp(1j*np.pi/4*np.arange(8)),
                             SCR=rng.integers(0, 8, size=160), GRAY={'1200': (0, 2, 6, 4)})
        scr = np.tile(rc.SCR, 36).reshape(144, 40)
        t = rng.integers(0, 4, size=(144, 20))
        gray = np.array(rc.GRAY['1200'])
        phase = scr.copy()
        phase[:, :20] = (scr[:, :20]+gray[t]) % 8
        for idx, bits in enumerate([()] + list(s.PAIRS)):
            b = idx % 4
            y = rc.PSK8[phase] * (.85-.33j)
            y += .26*(rng.normal(size=y.shape) + 1j*rng.normal(size=y.shape))
            for j, mask in s.PAIRS.get(bits, ()):
                f, i = b*36+j//20, j % 20
                y[f, i] *= rc.PSK8[(gray[t[f, i] ^ mask]-gray[t[f, i]]) % 8]
            x = s.pair_peak(rc, dict(r=y, tsym=phase))
            ok, z = port.screen(True, (y*np.conj(rc.PSK8[phase])).tolist(), t.tolist())
            self.assertEqual(x[1:], z[1:])
            self.assertAlmostEqual(x[0], z[0], places=9)
            self.assertEqual(ok, not bits)
            if bits:
                self.assertEqual(z[1:], (b, bits))

    def test_guard(self):
        self.assertEqual(port.screen(False, [], []), (False, None))
        for x in ([], [[math.nan]*40]*144):
            with self.assertRaises(ValueError):
                port.screen(True, x, [[0]*20]*144)
        refused = (s.q.WRONG, 0, False)
        self.assertEqual(s.reset_decision(refused, s.BASE), refused)
        self.assertEqual(s.reset_decision(s.ABSTAIN, (s.q.OPEN, 89, False)), s.ABSTAIN)
        self.assertFalse(s.safe(s.Counter(reset_loss=1)))
        self.assertFalse(s.safe(s.Counter(pair_bad=1)))
        self.assertFalse(s.safe(s.Counter(reset_new=1)))
        with self.assertRaises(ValueError):
            s.audit([], 11032000)
