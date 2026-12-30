# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from plurality604iq import build, strata, dominance, evaluate, tally, winners
from test_depth604im import exhaustive


class Plurality(TestCase):
    def test_circular_winner(self):
        inputs = [[0]*80]
        expected = [(0, 2**40)]
        for n in (6, 8, 10):
            for row in ([i % 5-2 for i in range(2*n)], [2**i for i in range(2*n)]):
                inputs.append(row)
                scores = exhaustive(n, row)
                expected.append((scores.index(max(scores)), scores.count(max(scores))))
        with TemporaryDirectory() as tmp:
            exe = Path(tmp)/'vote'
            build(exe)
            actual = winners(exe, inputs)
        for data, (v, count), (want, k) in zip(inputs, actual, expected, strict=True):
            self.assertEqual(count, k)
            if k == 1:
                self.assertEqual(v, want)
            elif len(data) < 80:
                scores = exhaustive(len(data)//2, data)
                self.assertEqual(scores[v], max(scores))

    def test_abstention(self):
        rows = [(i, 1) for i in range(1536)]
        self.assertIsNone(tally(rows)[2])
        rows[0] = rows[1]
        self.assertIsNone(tally(rows)[2])
        rows[24] = rows[1]
        self.assertEqual(tally(rows)[2], 1)
        self.assertTrue(evaluate(rows, 1)[-1])
        self.assertFalse(evaluate(rows, 2)[-1])
        rows[25] = 4, 2
        with self.assertRaises(ValueError):
            tally(rows)

    def test_same_word_required(self):
        a = [1]*500 + [2]*1036
        b = [1]*500 + [3]*1036
        self.assertEqual(dominance((a, a, b), 1)[1], 0)
        self.assertEqual(dominance((a, a, a), 1)[1], 1)

    def test_marginal_not_joint(self):
        # Same state at another rank and same rank at another state.
        x = list(range(1536))
        x[1] = x[24] = 2000
        self.assertEqual(strata((x,), 0)[2], (1, 0))
        x[2] = x[48] = 2000
        self.assertEqual(strata((x,), 0)[2], (1, 1))
        x[24], x[48] = 24, 48
        self.assertEqual(strata((x,), 0)[2], (0, 0))
