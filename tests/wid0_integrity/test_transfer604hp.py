# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from transfer604hp import transitions,FRESH,GT,HD,fy,paired,decision,summarize


class TestTransfer(TestCase):
    def test_no_overlap(self):
        seeds=[a[0] for _,a in FRESH+GT+HD+fy.KNOWN+fy.FRESH]
        self.assertEqual(len(set(seeds)),22)
        self.assertEqual([k for k,a in FRESH],[1,1,2,2])

    def test_changes(self):
        self.assertEqual(transitions('a','a','b'),(False,True,True))
        self.assertEqual(transitions('a','b','b'),(False,False,False))
        self.assertEqual(transitions('a','b','c'),(False,False,True))
        self.assertEqual(transitions('a',None,'a'),(True,False,False))
        self.assertEqual(transitions('a','a',None),(False,True,False))

    def test_abstention(self):
        self.assertIsNone(paired([{'a':2},{'b':2}]))
        self.assertIsNone(decision({'a':4,'b':4-1e-9}))
        self.assertIsNone(paired([{},{}]))
        with self.assertRaises(ValueError):
            summarize([])
