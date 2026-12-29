# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
import numpy as np

from batches927 import certify, solve


class Witnesses(unittest.TestCase):
    def setUp(self):
        self.A = np.array([[1,1,1,0,0],[1,0,0,1,0],[0,0,0,1,1]])
        self.need = np.array([2,1,1])
        self.use = np.array([1,1,0,0,1])
        self.pack = np.array([1,0,1])
        self.match = [1,2,0,4]

    def check(self):
        return certify(self.A,self.need,self.use,self.pack,self.match)

    def test_enumerated_range(self):
        from itertools import combinations, product
        choices = [list(combinations(np.flatnonzero(row),n))
                   for row,n in zip(self.A,self.need)]
        possible = {len(set().union(*r)) for r in product(*choices)}
        self.assertEqual(self.check(), (min(possible),max(possible)))
        self.assertEqual(solve(self.A,self.need)[0], self.check())

    def test_missing_slot(self):
        self.use[1] = 0
        with self.assertRaises(ValueError):
            self.check()

    def test_overlap(self):
        self.pack[1] = 1
        with self.assertRaises(ValueError):
            self.check()

    def test_gap(self):
        self.pack[2] = 0
        with self.assertRaises(ValueError):
            self.check()

    def test_duplicate_or_unavailable(self):
        for self.match in ([1,2,0,0],[1,2,4,3],[1,2,0,-1]):
            with self.assertRaises(ValueError):
                self.check()

    def test_multiplicity(self):
        self.A[0,1] = 2
        with self.assertRaises(ValueError):
            self.check()
