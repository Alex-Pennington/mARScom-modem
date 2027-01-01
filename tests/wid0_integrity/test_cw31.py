# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from cw31 import stable


class PrefixTest(unittest.TestCase):
    def setUp(self):
        self.data = (1).to_bytes(5, 'big') + (2).to_bytes(5, 'big')
        self.words = ['0 .5 0 0 1 1 1', '1 .5 0 0 9 9 9', '0 .3 0 0 2 2 2', '0 .2 0 1 3 4 4']

    def test_excludes_retry_and_rejected(self):
        self.assertTrue(stable(self.data, 2, self.words))

    def test_each_prior_stage(self):
        for i in (0, 2):
            for j in (4, 5):
                changed = self.words.copy()
                fields = changed[i].split()
                fields[j] = '7'
                changed[i] = ' '.join(fields)
                self.assertFalse(stable(self.data, 2, changed))

    def test_invalid(self):
        for data, words in [(self.data, self.words[:-1]), (self.data[:-1], self.words),
                            (bytes(10), self.words)]:
            with self.assertRaises(ValueError):
                stable(data, 2, words)
