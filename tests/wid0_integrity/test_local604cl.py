# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from edges604cl import place, edges
from spans604cl import np, span, contributions, ranks


class TestSpans(unittest.TestCase):
    def test_wrap(self):
        w = np.array([0, 1, (1 << 18)-1, 15734])
        for s in range(40):
            host = (1 << 40)-1
            z = place(w, s, host)
            np.testing.assert_array_equal(span(z, s, 18), w)
            self.assertTrue(np.all(span(z, (s+18)%40, 22) == (1 << 22)-1))

    def test_ties_and_absence(self):
        w = np.array([0, 1<<19, 1, 2])
        c = np.zeros((len(w), 40))
        self.assertEqual(ranks(w, 1, c, 0), (2, 3, 3, 3))
        self.assertEqual(ranks(w, 3, c, 0), (0, 0, 0, 3))

    def test_encoder_impulse(self):
        a = np.zeros((40, 2))
        a[:7] = (1, 2)
        np.testing.assert_array_equal(contributions([1], a)[0,:7], [-3,-1,-3,-3,3,1,-3])

    def test_full_choice(self):
        rng = np.random.default_rng(60412)
        w = rng.integers(0, 1 << 40, 100)
        t = int(w[9])
        soft = rng.normal(size=(40, 2))
        for s in (0, 16, 38):
            result = edges(w, t, soft, s)
            labels = np.unique(span(w, s, 18))
            for i, host in enumerate((t, w[0])):
                full = contributions(place(labels, s, host), soft).sum(1)
                self.assertEqual(result[3+i], int((full >= full[labels == span(t, s, 18)]).sum()))
