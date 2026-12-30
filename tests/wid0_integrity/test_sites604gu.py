# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from sites604gu import np,cohort,masks,GROUPS,minimal,aq


class SiteChecks(TestCase):
    def test_minimal_is_by_inclusion(self):
        self.assertEqual(minimal([False,True,False,True,False,True,True,True]),[(16,),(19,22)])
        self.assertEqual(minimal([False]*8),[])

    def test_arm_identity(self):
        u=np.zeros((40,15))
        u[:,7]=1
        full=aq.variants(u)[4]
        for sites,arm in zip(GROUPS,masks(u)):
            self.assertEqual(tuple(np.flatnonzero((arm!=u).any(axis=1))),sites)
            np.testing.assert_array_equal(arm[list(sites)],full[list(sites)])

    def test_selects_only_direct(self):
        a=np.array([[list('tx'),list('tx'),list('xt'),list('xy')],
                    [list('tx'),list('ty'),list('tt'),list('xy')]])
        lost,gained=cohort('t',a)
        np.testing.assert_array_equal(lost,[0])
        np.testing.assert_array_equal(gained,[2])
