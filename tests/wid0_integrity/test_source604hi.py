# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from source604hi import indices


class TestSources(TestCase):
    def test_match_before_ranking(self):
        opts=[('0','w','x')]+[('1','w','w')]*7+[('2','x','w')]
        self.assertEqual(indices(opts,'w'),[2,4,6])

    def test_disjoint(self):
        opts=[('0','w','w')]*4
        self.assertEqual(indices(opts,'w'),[1,2,3])
        with self.assertRaises(ValueError):
            indices(opts[1:],'w')
