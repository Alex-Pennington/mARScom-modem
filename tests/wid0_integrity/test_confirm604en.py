# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from confirm604en import np, margins, confirms, components, encoded
from fixed604em import evaluate


class TestConfirmation(TestCase):
    def test_margins_exclude_teacher(self):
        r = np.random.default_rng(60414)
        c = r.normal(size=(40, 2, 4)) + 1j*r.normal(size=(40, 2, 4))
        words = np.array([79, 100, 44, 72])
        for t in words:
            q = components(c, encoded(t))
            other = np.stack([evaluate(q, w) for w in words if w != t])
            expected = evaluate(q, t) - other.max(0)
            np.testing.assert_allclose(margins(c, words, t), expected, atol=1e-10)

    def test_tie_rejected(self):
        self.assertTrue(confirms(np.array([2., 1.])))
        for y in [-1., 0., 1e-9]:
            self.assertFalse(confirms(np.array([10., y])))
