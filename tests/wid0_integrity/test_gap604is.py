# SPDX-License-Identifier: GPL-3.0-or-later
from fractions import Fraction
import random
from unittest import TestCase

from gap604is import best_two, normalized
from test_depth604im import exhaustive


class Gap(TestCase):
    def test_all_starts(self):
        rng = random.Random(60419)
        for n in (6, 7, 8, 10):
            for values in ([0]*(2*n), [1 << i for i in range(2*n)],
                           [rng.randrange(-11, 12) for _ in range(2*n)]):
                scores = exhaustive(n, values)
                pair = best_two(values)
                self.assertEqual([s for s, w in pair], sorted(scores, reverse=True)[:2])
                self.assertNotEqual(pair[0][1], pair[1][1])
                for score, word in pair:
                    self.assertEqual(score, scores[word])

    def test_runner_from_winning_state(self):
        # Downweight only the coded positions touched by the last emitted bit.
        taps = ((0, 2, 3, 5, 6), (0, 1, 2, 3, 6))
        values = [1 if (6+j-9) % 10 in h else 256 for j in range(10) for h in taps]
        ranking = sorted(((s, i) for i, s in enumerate(exhaustive(10, values))), reverse=True)
        self.assertEqual(ranking[:2], [(2570, 0), (2550, 1)])
        self.assertGreater(ranking[1][0], ranking[2][0])
        self.assertEqual(best_two(values), ranking[:2])

    def test_zero_and_tied(self):
        self.assertEqual(normalized([3, -2], [(2, 1), (2, 2)]), 0)
        self.assertEqual(normalized([3, -2], [(3, 1), (2, 2)]), Fraction(1, 5))
        for row, pair in [([0], [(0, 1), (0, 2)]), ([1], [(2, 2), (2, 2)]),
                          ([1], [(0, 1), (2, 2)])]:
            with self.assertRaises(ValueError):
                normalized(row, pair)
