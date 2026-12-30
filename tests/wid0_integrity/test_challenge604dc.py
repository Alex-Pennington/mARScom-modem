# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from challenge604dc import query, Path


class TestQueries(unittest.TestCase):
    def run_query(self, log, value=0.5):
        with TemporaryDirectory() as tmp, patch('challenge604dc.replay', return_value=(1, log)):
            q = {3: value}
            query(Path(tmp), 1, (), {(4, 1): (q,)}, {(4, 1): [3, 5]})
            return q

    def test_block_arm_and_repeated_scores(self):
        log = ['BoundCQ query-1-4 3 0x1p-1', 'BoundCQ query-1-4 5 0x1p-2']
        self.assertEqual(self.run_query(log), {3: .5, 5: .25})
        with self.assertRaises(AssertionError):
            self.run_query(log, .25)
        with self.assertRaises(AssertionError):
            self.run_query(log[::-1])
        with self.assertRaises(AssertionError):
            self.run_query(log[:1])
