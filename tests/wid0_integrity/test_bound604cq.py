# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from bound604cq import layers, paths, np


def brute(start, t, q, depth, clean):
    group = {start}
    for step in range(1, depth+1):
        group = {v for w in group for v in q if (v^w).bit_count() <= 2 and q[v] > q[w]
                 and (not clean or not ((w^v) & ~(w^t)))}
        if t in group:
            return step
    return None


class TestBound(unittest.TestCase):
    def test_full_space(self):
        rng = np.random.default_rng(60440)
        for distance in (3, 4, 5, 6):
            start = 21
            t = start^((1 << distance)-1)
            for j, layer in enumerate(layers(start, t, 7, 3)):
                self.assertEqual(layer, {w for w in range(128) if (start^w).bit_count() <= 2*j
                                         and (t^w).bit_count() <= 2*(3-j)})
            for _ in range(12):
                q = dict(enumerate(rng.integers(0, 9, 128)))
                self.assertEqual(paths(start, t, q, 7, 3),
                                 tuple(brute(start, t, q, 3, clean) for clean in (False, True)))

    def test_detour(self):
        q = dict.fromkeys(range(32), 0)
        q.update({0: 1, 17: 2, 23: 3, 15: 4})
        self.assertEqual(paths(0, 15, q, 5, 3), (3, None))

    def test_equal_score_cannot_advance(self):
        self.assertEqual(paths(0, 7, dict.fromkeys(range(16), 1), 4, 3), (None, None))

    def test_strict_dominance(self):
        from dominance604cq import stronger
        scores = np.array([[.2, .4, .3], [.3, .5, .4], [.3, .4, .5],
                           [.21, .41, .3+1e-12], [.3, .8, .29]])
        self.assertEqual(stronger(scores, 0), 1)

    def test_fresh_setup_without_greedy_trace(self):
        from tempfile import TemporaryDirectory
        from bound604cq import setup, Path
        with TemporaryDirectory() as tmp:
            p = Path(tmp)
            f = p/'cn-1-0-1.npz'
            np.savez(f, target=0, pool=[1023, 2047], ids=[1023, 2047], scores=[[1], [2]])
            selected, _, _, ask = setup(p, 1, 0, 1, greedy=False)
            self.assertEqual(selected, {1: 1023})
            self.assertEqual(ask, set().union(*layers(1023, 0)))
            np.savez(f, target=0, pool=[63], ids=[63], scores=[[1]])
            with self.assertRaises(AssertionError):
                setup(p, 1, 0, 1, greedy=False)
