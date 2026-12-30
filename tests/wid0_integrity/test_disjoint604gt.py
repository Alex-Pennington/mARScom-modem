# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from disjoint604gt import np,proposal_counts,PANEL,fy,gp


class Transfer(TestCase):
    def test_identity(self):
        a=np.array([list('ttxxxabt'),list('ttxxxbct')])
        b=np.array([list('txxytxxt'),list('txxytxyt')])
        counts=proposal_counts('t',a,b)
        self.assertEqual(counts,{'kept':2,'gain':1,'loss':1,'new wrong':3,
                                 'gone wrong':2,'changed wrong':1,
                                 'same wrong':1,'lost to wrong':1})
        with self.assertRaises(ValueError):
            proposal_counts('t',a,b[:,:4])

    def test_unseen(self):
        ids={v[0] for _,v in PANEL}
        self.assertEqual(len(ids),4)
        self.assertTrue(ids.isdisjoint({v[0] for _,v in fy.KNOWN+fy.FRESH}))
        self.assertEqual([k for k,v in PANEL],[1,1,2,2])
        self.assertEqual(gp.TRIPLES[3],(16,19,22))
