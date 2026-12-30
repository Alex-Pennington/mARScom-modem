# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from access604ib import EXPECTED, inputs, summarize


class Access(unittest.TestCase):
    def test_roster(self):
        seeds = [int(args[0]) for args in inputs()]
        self.assertEqual(len(seeds), 9)
        self.assertEqual(set(seeds), set(EXPECTED))

    def test_shadow_agrees_on_wrong_word(self):
        trace = ('Win 0 -1 0 .2 .1\n' + 'Rank 0 0\n'*1537 +
                 ''.join(f'View 0 {i} 0 3 3\n' for i in range(1, 1537)) +
                 'Scores 0 1 1 1 1\nJoint 0 1 1 1 1e300\n')
        r = summarize(trace, 0, 0, 0, 1)
        self.assertEqual(r['errors'], [2]*4)
        self.assertEqual((r['distance'], r['hits'][-1]), (1, 0))
        for bad in [trace.replace('.2 .1', '.2 .3'), trace.replace('1 1 1 1e300', '1 1 0 1e300'),
                    trace.replace('View 0 2 ', 'View 0 1 ')]:
            with self.assertRaises(ValueError):
                summarize(bad, 0, 0, 0, 1)
