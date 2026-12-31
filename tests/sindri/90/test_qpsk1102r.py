# SPDX-License-Identifier: GPL-3.0-or-later
import math
from types import SimpleNamespace
import unittest

import numpy as np

import qpsk1102r as q
import scalar1102r as s


class QPSK(unittest.TestCase):
    def test_independent_read_order(self):
        # Transmit an impulse from a zero register, then read the matrix.
        order = [40*((n//40 + 19*(n % 40)) % 36) + (9*n) % 40 for n in range(1440)]
        inverse = np.argsort(order)
        for bit in range(714):
            changes = []
            reg = 64
            for i in range(bit, bit+7):
                for k, poly in enumerate((0x5b, 0x79)):
                    if (reg & poly).bit_count() % 2:
                        j = int(inverse[2*i+k])
                        changes.append((j//2, 1 if j % 2 else 2))
                reg >>= 1
            self.assertEqual(tuple(sorted(changes)), s.ALL[bit])
            visible = tuple(sorted(c for c in changes if c[0] < 680))
            self.assertEqual(s.EVENTS.get(bit, ()), visible if len(visible) < 10 else ())
        self.assertEqual(s.LIMIT, math.log(1268 / 1e-6))

    def test_complex_rotations(self):
        rng = np.random.default_rng(11030999)
        rc = SimpleNamespace(PSK8=np.exp(1j*np.pi/4*np.arange(8)),
                             SCR=rng.integers(0, 8, size=160))
        scr = np.tile(rc.SCR, 36).reshape(144, 40)
        t = rng.integers(0, 4, size=(144, 20))
        gray = np.array([0, 2, 6, 4])
        phase = scr.copy()
        phase[:, :20] = (scr[:, :20]+gray[t]) % 8
        for b, bit in [(0, 364), (1, 413), (2, 3), (3, 2)]:
            y = rc.PSK8[phase] * (.82-.31j)
            y += .30*(rng.normal(size=y.shape) + 1j*rng.normal(size=y.shape))
            for j, mask in s.EVENTS[bit]:
                f, i = b*36+j//20, j % 20
                y[f, i] *= rc.PSK8[(gray[t[f, i] ^ mask]-gray[t[f, i]]) % 8]
            peak = q.strongest(rc, dict(r=y, tsym=phase))
            # Independent unrotated residual sum for the injected event.
            sl = slice(b*36, b*36+34)
            z = y[sl, 20:] / rc.PSK8[scr[sl, 20:]]
            zz = np.column_stack((np.vstack((z[0], z[:-1])), z))
            gain = zz.mean(1)
            var = np.median(abs(zz-gain[:, None])**2, axis=1)/np.log(2)
            total = 0
            for j, mask in s.EVENTS[bit]:
                r, i = divmod(j, 20)
                f = b*36+r
                old = rc.PSK8[phase[f, i]]
                new = rc.PSK8[(scr[f, i]+gray[t[f, i] ^ mask]) % 8]
                change = abs(y[f, i]-gain[r]*old)**2 - abs(y[f, i]-gain[r]*new)**2
                total += np.clip(change/max(var[r], np.median(var)), -10, 10)
            self.assertEqual(peak[1:], (b, bit))
            self.assertAlmostEqual(total, peak[0], places=9)
            self.assertGreater(total, s.LIMIT)

    def test_boundaries(self):
        self.assertEqual(s.screen(False, [], []), (False, None))
        self.assertEqual(q.apply((q.OPEN, 89, False), None), (q.OPEN, 89, False))
        ok = (q.OK, 360, True)
        self.assertEqual(q.apply(ok, (s.LIMIT, 0, 3)), (q.OPEN, 0, False))
        self.assertEqual(q.apply(ok, (s.LIMIT-1e-6, 0, 3)), ok)
        with self.assertRaises(ValueError):
            q.audit([], [q.BASE[1]])

    def test_tail_and_invalid_input(self):
        y = [[1j]*40 for _ in range(144)]
        t = [[0]*20 for _ in range(144)]
        for b in range(4):
            for j in (34, 35):
                y[36*b+j] = [float('nan')]*40
        self.assertEqual(s.screen(True, y, t)[0], True)
        for rows, labels in [(y[:-1], t), (y, [[-1]*20]*144), ([[float('nan')]*40]*144, t)]:
            with self.assertRaises(ValueError):
                s.screen(True, rows, labels)
