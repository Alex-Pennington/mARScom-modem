# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from family604dt import bound, np


class TestFamily(unittest.TestCase):
    def test_symmetric(self):
        for x in (.4, .5, .6):
            g = np.array([[x-1, x], [x, x-1]])
            lo, hi, w, y = bound(g)
            self.assertAlmostEqual(lo, x-.5)
            self.assertAlmostEqual(hi, lo)
            np.testing.assert_allclose(w, [.5, .5])
            np.testing.assert_allclose(y, [.5, .5])

    def test_redundant(self):
        lo, hi, _, _ = bound(np.array([[.1, -.5], [.3, .3], [.1, -.5]]))
        self.assertAlmostEqual(lo, .1)
        self.assertAlmostEqual(hi, lo)
