# SPDX-License-Identifier: GPL-3.0-or-later
"""Waveform and stage checks. No receiver run or data files required."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import ramp603b as ramp

import numpy as np

from ramp603b import CARRIER, delay, fourier, target_detail


class Rendering(unittest.TestCase):
    def test_driver(self):
        # Run the real paired render loop without building or running a modem.
        x = np.sin(.8*np.arange(8192))
        fixture = np.zeros(240, dtype=int), x, np.zeros_like(x), 512

        def receive(*args):
            return dict(fields=[1, 1, 1, 240], verdict='E',
                        errors=[[0]*3]*6, changed=[]), (), 1, ''

        with TemporaryDirectory() as temp, redirect_stdout(StringIO()), \
                patch.object(ramp, 'fixture', return_value=fixture), \
                patch.object(ramp, 'receive', receive), patch.object(ramp, 'ANCHORS', {}):
            ramp.experiment(Path(temp))
            rows = [json.loads(s) for s in (Path(temp)/'summary.jsonl').read_text().splitlines()]
        for seed in ramp.HELD:
            self.assertEqual([(r['sign'], r['arm']) for r in rows if r['seed'] == seed],
                             [(0, 'base'), (0, 'cleaner'), (0, 'null')] +
                             [(s, a) for s in (1, -1) for a in ('cubic', 'fourier', 'residual')])

    def test_signed_delays_and_ties(self):
        j = np.arange(512)
        d = np.zeros(len(j))
        d[12:-12] = np.resize([.5, -.5, 1.5, -1.5, 3.6, -3.6, 1, -1], len(j)-24)
        for f in (0, 975, 1800, 2475, 4800):
            with self.subTest(hz=f):
                w = 2*np.pi*f/9600
                x = np.cos(w*j)
                y, err = fourier(x, d)
                # Includes carrier invariance and the positive Nyquist convention.
                np.testing.assert_allclose(y, np.cos(w*j-(w-CARRIER)*d), atol=2e-12, rtol=0)
                self.assertLess(err, 2e-12)
                np.testing.assert_array_equal(y[d == 0], x[d == 0])

    def test_mixed_spectrum(self):
        x = np.random.default_rng(31029).normal(size=256)
        d = np.zeros(len(x))
        d[8:-8] = np.linspace(-3.6, 3.6, len(x)-16)
        y, _ = fourier(x, d)
        # Independent direct Fourier sum at every point.
        a = np.fft.fft(x)[:129]
        a[1:-1] *= 2
        phase = np.outer(np.arange(256)-d, 2*np.pi*np.arange(129)/256)
        direct = np.exp(1j*(phase+CARRIER*d[:, None])) @ a / 256
        np.testing.assert_allclose(y, direct.real, rtol=0, atol=2e-12)
        np.testing.assert_array_equal(fourier(x, np.zeros(len(x)))[0], x)

    def test_ramp_support(self):
        n, start = 10000, 512
        d = delay(n, start, 1)
        np.testing.assert_array_equal(d, -delay(n, start, -1))
        self.assertTrue(np.all(d[:start+256+1] == 0))
        self.assertTrue(np.all(d[start+26*128:start+40*128+1] == 3.6))
        self.assertTrue(np.all(d[start+48*128:] == 0))
        self.assertAlmostEqual(d[start+14*128], 1.8)
        self.assertAlmostEqual(d[start+44*128], 1.8)


class StageAudit(unittest.TestCase):
    def detail(self, q, alt, measured, lag, called):
        stage = ['110'+'0'*37, '011'+'0'*37, '011'+'0'*37]
        words = {1: dict(q=q, alt=alt, bits=stage)}
        state = {(1, 'E'): [1, 0, 1, 4, 0, measured, lag]}
        return target_detail(words, state, np.zeros(240, dtype=int), called)

    def test_eligibility(self):
        row = self.detail(.25, False, 0, 0, False)
        self.assertFalse(row['measured'])
        self.assertEqual([row[k] for k in ('repaired', 'introduced', 'persistent')], [1, 1, 1])
        self.detail(.25, True, 1, 10, True)
        self.detail(.32, True, 1, 10, False)
        self.detail(.30, True, 1, 0, False)
        self.detail(.24, True, 1, 10, False)

    def test_inconsistent_call(self):
        with self.assertRaises(AssertionError):
            self.detail(.28, False, 1, 10, True)
        with self.assertRaises(AssertionError):
            self.detail(.28, True, 1, 10, False)
        with self.assertRaises(AssertionError):
            self.detail(.28, True, 0, 0, False)


if __name__ == '__main__':
    unittest.main()
