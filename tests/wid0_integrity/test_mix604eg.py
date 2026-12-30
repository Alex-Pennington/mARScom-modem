# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from joint604eg import joint, np
from list514 import paths, digits
from mix604eg import mix, WEIGHT


class TestMixedLists(TestCase):
    def test_fixed_order(self):
        c = np.zeros((40, 15, 4), complex)
        c[:, 5] = 2j
        c[:, 7] = 3
        u = np.zeros(c.shape[:2], bool)
        u[0, 5] = u[1, 7] = True
        x, mask = mix(c, u)
        self.assertTrue(mask.all())
        np.testing.assert_allclose(x, (2j+3*WEIGHT) / np.hypot(1, abs(WEIGHT)))
        u[2, 4] = True
        with self.assertRaises(AssertionError):
            mix(c, u)

    def test_separable(self):
        x, y = np.random.default_rng(60401).normal(size=(2, 40))
        q = np.column_stack((x+y, x-y, y-x, -x-y))
        bits, _, _ = paths(q, width=3)
        expected = bits @ (1 << np.arange(40))
        np.testing.assert_array_equal(np.sort(joint(q, 3)), np.sort(expected))

    def test_joint(self):
        word = 0xa7d1b8c094
        target = digits(((word >> np.arange(40)) & 1)[None])[0]
        q = np.zeros((40, 4))
        q[np.arange(40), target] = 1.
        words = joint(q, 2)
        self.assertEqual(len(np.unique(words)), 128)
        self.assertEqual(words[0], word)
