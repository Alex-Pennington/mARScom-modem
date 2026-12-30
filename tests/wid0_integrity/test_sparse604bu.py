# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import numpy as np

from sparse604bu import scores, ranks, rescore
from drop604bu import terminal, winners
from list514 import paths


class SparseTest(unittest.TestCase):
    def test_rank_and_global(self):
        rng = np.random.default_rng(604)
        v = rng.normal(size=80)
        a, b = v.reshape(40, 2).T/2
        words, _, q = paths(np.column_stack((a+b, a-b, b-a, -a-b)), width=6)
        np.testing.assert_allclose(terminal(v[None])[0], q.reshape(64, 6).max(1))
        for i in [0, 1, 3, 4, 5]:
            self.assertEqual(ranks(words[i], v[None], 4).item(), min(i+1, 5))
        self.assertTrue(winners(words[q.argmax()], v[None]).item())
        self.assertFalse(winners(words[q.argmin()], v[None]).item())
        with self.assertRaises(AssertionError):
            ranks(words[0], np.zeros((1, 80)))

    def test_teacher_and_drop(self):
        rng = np.random.default_rng(605)
        shape = (40, 3, 4)
        c = rng.normal(size=shape)+1j*rng.normal(size=shape)
        u = rng.random(shape[:2]) > .3
        labels = rng.integers(4, size=(3, 40))
        native = scores(c, u, labels)
        drop = np.array([0, 17, 39])
        muted = scores(c, u, labels, drop)
        for i, (row, k) in enumerate(zip(labels, drop)):
            np.testing.assert_allclose(native[i], rescore(c, u, row), atol=1e-12)
            other = row.copy()
            other[k] = (row[k]+1) % 4
            np.testing.assert_allclose(muted[i], scores(c, u, other[None], [k])[0])
            # Self-exclusion and symbols beyond the gain window stay unchanged.
            keep = (np.abs(np.arange(40)-k) > 8) | (np.arange(40) == k)
            np.testing.assert_allclose(muted[i].reshape(40, 2)[keep],
                                       native[i].reshape(40, 2)[keep])
