# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import escape604ji as e


def brute(values, threshold):
    n = len(values)//2
    for w in range(1 << n):
        bits = [(w >> i) & 1 for i in reversed(range(n))]
        score = 0
        for i in range(n):
            state = sum(bits[(i+6-k) % n] << k for k in range(7))
            for j, tap in enumerate((109, 79)):
                score += values[2*i+j]*(1-2*((state & tap).bit_count() % 2))
        if score > threshold:
            yield score, w


class Escape(TestCase):
    def test_exhaustive(self):
        for values in [[2, -5, 1, 0]*3, list(range(-8, 8)), [3**61, -2]*7]:
            for score in [0, -sum(map(abs, values)), sum(map(abs, values))]:
                hits, complete = e.above(values, score)
                self.assertTrue(complete)
                self.assertEqual(sorted(hits), sorted(brute(values, score)))

    def test_ties_excluded(self):
        self.assertEqual(e.above([0]*80, 0), ([], True))

    def test_cap(self):
        values = [1, 0]*6
        count = len(list(brute(values, 0)))
        self.assertTrue(e.above(values, 0, count)[1])
        hits, complete = e.above(values, 0, count-1)
        self.assertFalse(complete)
        self.assertEqual(len(hits), count-1)

    def test_invalid(self):
        for v in [[1]*11, [0]*13, [0.5]*80]:
            with self.assertRaises(ValueError):
                e.above(v, 0)
        with self.assertRaises(ValueError):
            e.above([1]*12, -13)

    def test_empty_incomplete(self):
        self.assertEqual(e.certify([], [], [], [], False)[0], 'open')
        self.assertEqual(e.certify([], [], [], [], True)[0], 'blocked')
