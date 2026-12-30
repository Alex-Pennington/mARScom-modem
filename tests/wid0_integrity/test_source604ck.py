# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from source604ck import distinct, triples


class TestSources(unittest.TestCase):
    def test_radius_and_limit(self):
        self.assertEqual(distinct([0, 1, 3, 7, 6, 56, 448], 3), [0, 7, 56])

    def test_exact_arcs(self):
        self.assertEqual(list(triples([1, 2, 4], 7, 3)), [((0, 1, 2), (1, 2, 3))])
        self.assertEqual(list(triples([1, 2], 7, 3)), [])

    def test_wrap(self):
        self.assertIn(((1, 2, 3), (2, 3, 1)), list(triples([9, 2, 4], 15, 4)))
