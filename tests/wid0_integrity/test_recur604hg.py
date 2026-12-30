# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from recur604hg import classify,edits,sources


class TestRecurrence(TestCase):
    def test_distinct_positions(self):
        self.assertEqual(classify([(1,-1),(-1,1)]),(1,1,0,0))
        self.assertEqual(classify([(1,1),(-1,-1)]),(1,1,1,0))
        self.assertEqual(classify([(0,1),(1e-9,0)]),(0,1,0,2))

    def test_first_source_requires_joint_match(self):
        opts=[('0','x','y'),('1','y','x'),('2','x','x'),('3','x','x')]
        self.assertEqual(list(sources(1,('x',opts,None,None,None,None))),
                         [('shared',2,'x')])

    def test_all_edits(self):
        t='109ab04cf2'
        self.assertEqual({int(x,16)^int(t,16) for x in edits(t)},
                         {1<<i for i in range(40)})
