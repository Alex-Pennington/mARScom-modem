# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from cw01_stock import ROOT, HERE
from cw62_audit import contrast
try:
    import numpy as np
except ImportError:
    np = None
else:
    import cw62_audio as audio


class BitCounts(unittest.TestCase):
    def test_equal_total_with_different_bits(self):
        self.assertEqual(contrast(3, 5, 0), dict(added=1, fixed=1, retained=1, intact=37))


@unittest.skipIf(np is None, 'NumPy is required for CW62 saved-audio contrasts')
class Audio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with TemporaryDirectory() as d:
            binary = Path(d)/'basis'
            subprocess.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off',
                            '-I'+str(ROOT/'third_party/m110-modem/src'),
                            HERE/'cw62_basis.cpp', '-o', binary], check=True, timeout=40)
            cls.basis, cls.pulse = audio.tables(binary)

    def test_support(self):
        a, b = 0x1234567890, 0xedcba9876f
        def encode(word):
            return audio.encode(word, self.basis)
        self.assertFalse(encode(0).any())
        np.testing.assert_array_equal(encode(a ^ b), encode(a) ^ encode(b))
        for parity in (0, 1):
            self.assertTrue(np.all((self.basis[:, parity::2] != 0).sum(axis=1) == 5))
        with self.assertRaises(ValueError):
            encode(2**40)

    def test_reversal_and_empty_group(self):
        s = np.tile(np.arange(4), (40, 1))
        a = np.zeros(40, dtype=int)
        b = np.ones_like(a)
        self.assertEqual(audio.margins(s, a, b), (1., 1.))
        self.assertEqual(audio.margins(s, b, a), (-1., -1.))
        b[::2] = 0
        self.assertEqual(audio.margins(s, a, b), (0., 1.))

    def test_fit_scope_and_direction(self):
        word = 0x92735019e7
        a = audio.encode(word, self.basis)
        x = np.zeros((2, 40, 128))
        carrier = np.exp(2j*np.pi*1800*np.arange(32, 96)/9600)
        x[:, :, 32:96] = (self.pulse[np.arange(40), a]*carrier).real
        def score():
            return audio.scores(x.ravel(), 0, word, self.basis, self.pulse)
        hz, s = score()
        self.assertLessEqual(abs(hz-1800), 8)
        for mask in self.basis:
            self.assertGreater(min(audio.margins(s, a ^ mask, a)), 0.)
        x[:, :, :32] = 1000
        x[:, :, 96:] = -1000
        np.testing.assert_array_equal(score()[1], s)
        x[1] = 1.
        self.assertEqual(score()[0], hz)
        x[:] = 0.
        with self.assertRaises(ValueError):
            score()
