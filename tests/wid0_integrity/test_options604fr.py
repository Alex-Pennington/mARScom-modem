# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from options604fr import summarize


class Proposals(TestCase):
    def setUp(self):
        self.truth='0'*10
        self.rows=[(f'{i<<34|j:010x}',self.truth,'f'*10)
                   for i in range(64) for j in range(24)]

    def test_multiplicity(self):
        self.assertEqual(summarize(self.truth,self.rows),
                         [(1536,0,1,1),(1,0,1536,1536),(1,40,0,1536)])

    def test_missing_duplicate_and_imbalance(self):
        for wrong in [self.rows[:-1],self.rows[:-1]+self.rows[:1],
                      self.rows[:-1]+[('0000000100',self.truth,self.truth)]]:
            with self.assertRaises(AssertionError):
                summarize(self.truth,wrong)
