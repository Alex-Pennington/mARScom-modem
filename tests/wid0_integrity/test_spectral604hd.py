# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from spectral604hd import FRESH,decision,paired,np,fy,frozen
from disjoint604gt import PANEL


class FrozenCheck(TestCase):
    def test_identity_and_ties(self):
        a={'x':2,'y':1}
        self.assertEqual(paired([a,a]),'x')
        self.assertIsNone(paired([a,{'y':2,'x':1}]))
        self.assertIsNone(paired([a,{'x':2,'y':2-1e-9}]))
        self.assertEqual(decision({'x':-1}),'x')
        self.assertIsNone(decision({}))
        with self.assertRaises(ValueError):
            decision({'x':np.nan})

    def test_independent_ids(self):
        new={v[0] for _,v in FRESH}
        self.assertEqual(len(new),4)
        self.assertTrue(new.isdisjoint({v[0] for _,v in fy.KNOWN+fy.FRESH+PANEL}))
        self.assertEqual([k for k,v in FRESH],[1,1,2,2])

    def test_frozen(self):
        w=frozen()
        self.assertAlmostEqual(w.sum(),1)
        self.assertEqual(len(w),21)
        self.assertEqual(np.flatnonzero(w).tolist(),[0,1,2,5,10,11,12,13,14,16,17,18])
        self.assertTrue((w>=0).all())
