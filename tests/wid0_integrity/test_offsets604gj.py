# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from offsets604gj import arms,ranks,np


class Masks(TestCase):
    def test_additions_preserve_selected(self):
        m=np.zeros((40,15))
        m[:,7]=1
        m[17,9]=m[0,3]=1
        old=m.copy()
        a=dict(arms(1,m))
        self.assertEqual(list(a),['base','2','3','4','234'])
        self.assertEqual([int((v-m).sum()) for v in a.values()],[0,1,2,2,5])
        np.testing.assert_array_equal(np.maximum.reduce([a[k] for k in '234']),a['234'])
        np.testing.assert_array_equal(old,m)

    def test_reverse_only_removes_side_observations(self):
        m=np.ones((40,15))
        rev=dict(arms(4808288,m))['reverse']
        self.assertEqual(np.flatnonzero((m!=rev).any(axis=1)).tolist(),[22,33,35])
        self.assertTrue(np.all(rev[:,7]))
        self.assertEqual(int((m-rev).sum()),42)

    def test_rank_counts_strict_competitors(self):
        self.assertEqual(ranks(np.array([[1,1,0,2],[1,0,5,6]]),[0,3],(0,1)),(2,1))
