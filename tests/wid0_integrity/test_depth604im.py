# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
import random
from tempfile import TemporaryDirectory
from unittest import TestCase

from depth604im import compile_audit, integers, observations, profile, rank


def exhaustive(n, values):
    # Circular convolution in transmitted order, independent of trellis recursion.
    def score(word):
        bits = [(word >> (n-1-i)) & 1 for i in range(n)]
        result = 0
        for j in range(n):
            for h, taps in enumerate(((0, 2, 3, 5, 6), (0, 1, 2, 3, 6))):
                bit = sum(bits[(6+j-k) % n] for k in taps) % 2
                result += (1-2*bit)*values[2*j+h]
        return result
    return [score(w) for w in range(1 << n)]


class Depth(TestCase):
    def test_closed_counts(self):
        rng = random.Random(604)
        cases, expected = [], []
        for n in (6, 7, 8, 9, 10):
            for values in ([0]*(2*n), [rng.randrange(-3, 4) for _ in range(2*n)],
                           [1 << i for i in range(2*n)]):
                scores = exhaustive(n, values)
                best = scores.index(max(scores))
                for w in (best, 1, 3, 42, scores.index(min(scores))):
                    cases.append((w, best, [v/32 for v in values]))
                    above = sum(x > scores[w] for x in scores)
                    ties = scores.count(scores[w])
                    expected.append((above, min(ties, 257)) if above < 256 else (256, -1))
        with TemporaryDirectory() as tmp:
            exe = Path(tmp)/'audit'
            compile_audit(exe)
            self.assertEqual(rank(exe, cases), expected)

    def test_exact_scaling(self):
        self.assertEqual(integers([-.25, 0., 1., 2.0**-90]), [-2**88, 0, 2**90, 1])
        with self.assertRaises(ValueError):
            integers([2.0**-120, 1.])
        with self.assertRaises(ValueError):
            integers([float('nan')])

    def test_paired_budget(self):
        base = [(256, -1)]*3072
        base[:8] = [(0, 1), (255, 1), (23, 2), (0, 1), (23, 1), (23, 1), (0, 1), (256, -1)]
        self.assertEqual(profile(base), ((2, 3, 4), (1, 2, 3), (0, 1, 3), 1))
        with self.assertRaises(ValueError):
            profile(base[2:])

    def test_path_binding(self):
        rows = []
        for n in range(1536):
            label = str(hex(((n//24) << 34) | (n % 24)))
            for k in range(2):
                rows.append(['Soft', '8', str(n+1), str(k), label]+['0x1p-1']*80)
            rows.append(['View', '8', str(n+1), label, '0', '1'])
        self.assertEqual(sum(1 for _ in observations(rows, 8)), 3072)
        for i, j in ((0, 1), (2, 5), (1, 7)):
            rows[i], rows[j] = rows[j], rows[i]
            with self.assertRaises(ValueError):
                list(observations(rows, 8))
            rows[i], rows[j] = rows[j], rows[i]
