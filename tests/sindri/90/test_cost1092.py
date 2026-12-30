# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from cost1092 import winners,check,path_cost


class CostAudit(unittest.TestCase):
    def test_ties(self):
        v = [0]*1420
        self.assertEqual(check(v,winners(v),662,0),([0]*4,[(696,0)]))

    def test_sign(self):
        v = [1]*1420
        h = winners(v)
        self.assertEqual(path_cost(v,h[-1],709),0)
        a,ta = check(v,h,662,0)
        b,tb = check(v,h,662,1)
        self.assertEqual(a,[-x for x in b])
        self.assertEqual((ta,tb),([(696,1)],[(696,-1)]))
