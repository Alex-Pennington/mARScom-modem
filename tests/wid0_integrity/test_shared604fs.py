# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from shared604fs import compare


class Agreement(TestCase):
    def test_unpaired_counts_do_not_agree(self):
        r=compare('0',[(0,'0','1'),(1,'1','0')])
        self.assertIsNone(r['rank'])
        self.assertEqual((r['agree'],r['exact'],r['success']),(0,0,False))

    def test_tie_fails(self):
        r=compare('0',[(0,'0','0'),(1,'1','1')])
        self.assertEqual((r['rank'],r['tied_at_truth'],r['success']),(1,2,False))

    def test_shared_wrong(self):
        r=compare('0',[(0,'0','0'),(1,'3','3'),(2,'3','3'),(3,'3','1')])
        self.assertEqual((r['rank'],r['all_three'],r['wrong_counts']),(2,1,[(3,2,2,2)]))

    def test_correct(self):
        r=compare('0',[(0,'0','0'),(1,'0','0'),(2,'1','2')])
        self.assertTrue(r['success'])
        self.assertEqual((r['best_wrong'],r['wrong_mode_overlap']),(0,0))
