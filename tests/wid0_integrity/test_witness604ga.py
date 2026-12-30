# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from contextlib import redirect_stdout
from io import StringIO
from witness604ga import Q,interval,winner,split,np


class Witness(TestCase):
    def test_blocking_endpoints(self):
        parts=dict(a=(4,1),b=(4,0),c=(5,2),d=(4,1),e=(5,3))
        _,bounds,blocked=interval(0,'a',set('bcde'),parts)
        self.assertIsNone(bounds)
        self.assertEqual(blocked,set('bcd'))
        self.assertEqual(interval(0,'a',{'e'},parts)[1],(Q(1,2),False,Q(1),True))

    def test_different_rival_can_close_each_end(self):
        parts=dict(a=(4,2),b=(3,0),c=(5,4))
        _,bounds,blocked=interval(0,'a',{'b','c'},parts)
        self.assertIsNone(bounds)
        self.assertFalse(blocked)
        self.assertEqual(winner({'b','c'},parts,1),'b')

    def test_symbol_partitions(self):
        delta=np.zeros((2,40,15))
        delta[0,19,7]=2
        delta[1,20,9]=3
        with redirect_stdout(StringIO()):
            group,fold=split(delta,np.ones((40,15)))
        np.testing.assert_array_equal(group,[[0,2,0,0],[0,0,3,0]])
        np.testing.assert_array_equal(fold,[[0,0,0,2],[3,0,0,0]])
