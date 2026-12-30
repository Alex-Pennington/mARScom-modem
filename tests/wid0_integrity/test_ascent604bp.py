# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from ascent604bp import np, ascend
from full604bo import ball
from list514 import digits


class AscentTest(unittest.TestCase):
    def test_shells(self):
        t = np.arange(40) % 2
        d = (ball(t) != t).sum(1)
        self.assertEqual(d.tolist(), [1]*40+[2]*780)

    def test_two_bit_repair_and_limit(self):
        t = np.arange(40) % 2
        c = np.zeros((40, 15, 4), complex)
        c[np.arange(40), 7, digits(t[None])[0]] = 1
        w = np.zeros(30)
        w[7] = 1
        v = t.copy()
        v[[3, 39]] ^= 1
        path, state = ascend(c, w, v[None], 0)
        self.assertEqual((len(path), state), (1, 'limit'))
        path, state = ascend(c, w, v[None])
        self.assertEqual((len(path), state), (2, 'stop'))
        np.testing.assert_array_equal(path[-1], t)

    def test_tied_start(self):
        c = np.zeros((40, 15, 4), complex)
        path, state = ascend(c, np.ones(30), np.eye(40, dtype=int))
        self.assertEqual((path, state), ([], 'tie'))
