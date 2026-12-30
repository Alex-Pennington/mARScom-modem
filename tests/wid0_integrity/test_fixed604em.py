# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from fixed604em import np, components, evaluate, encoded
from lagbound604ej import parts
from lagtransfer604ek import WEIGHTS


class TestFixed(TestCase):
    def test_per_tap(self):
        rng = np.random.default_rng(60413)
        c = rng.normal(size=(40, 2, 4)) + 1j*rng.normal(size=(40, 2, 4))
        word = 0x12345678ab
        labels = encoded(word)
        q = components(c, labels)
        expected = parts(c[np.arange(40), :, labels][None])[0]*WEIGHTS
        np.testing.assert_allclose(evaluate(q, word), expected.sum(0), atol=1e-10)

    def test_channel_isolation(self):
        c = np.ones((40, 2, 4), complex)
        c[:, 0, :] = 0
        a, b = evaluate(components(c, encoded(5)), 7)
        self.assertEqual(a, 0)
        self.assertGreater(b, 0)
