# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from joint1094 import np,delta,interaction,FIVE,THREE


class JointCost(unittest.TestCase):
    def test_overlap(self):
        a,b,c = [delta([0]*720,x) for x in (FIVE,THREE,FIVE|THREE)]
        v = np.zeros(len(a),int)
        v[1324:1326] = [3,5]
        self.assertEqual(interaction(a,b,c,v),([16,16,0],-32))

    def test_disjoint(self):
        a,b,c = [delta([1]*100,x) for x in ({8},{15},{8,15})]
        self.assertEqual(interaction(a,b,c,np.ones(len(a),int))[1],0)
