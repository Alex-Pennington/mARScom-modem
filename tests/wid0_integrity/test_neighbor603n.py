# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from neighbor603n import choose, LAGS, DISCOVERY, CONTROLS, EDGE


def fit(lag):
    return {x:float(x==lag) for x in LAGS}


class Delay(unittest.TestCase):
    def test_selection(self):
        self.assertEqual(len(set(DISCOVERY+CONTROLS+EDGE)),15)
        self.assertEqual(len(LAGS),48)
        self.assertEqual(choose({0:fit(31),2:fit(31),4:fit(-8)},1),([0,2],31))
        self.assertEqual(choose({0:fit(-31),2:fit(-31)},3),([2,0],-31))

    def test_abstain(self):
        self.assertIsNone(choose({0:fit(8)},1)[1])
        self.assertIsNone(choose({0:fit(8),2:fit(-8)},1)[1])
        with self.assertRaises(AssertionError):
            choose({1:fit(8)},1)
