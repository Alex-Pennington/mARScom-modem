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

    def test_local_and_direction(self):
        from local603p import local
        fits = {0:fit(-27),2:fit(-27)}
        self.assertEqual(choose(fits,1,-15)[1],-27)
        self.assertIsNone(choose(fits,1,15)[1])
        self.assertIsNone(local(fits,1,-15))
        self.assertIsNone(local({0:fit(9)},1,8))
        self.assertEqual(local({0:fit(9),2:fit(9)},1,8),9)
        self.assertEqual(local({0:fit(-30),2:fit(-30)},1,-31),-30)

    def test_separation(self):
        from direction603o import PRIOR, CHALLENGE
        self.assertEqual(len(set(PRIOR+CHALLENGE)),21)

    def test_six_bit_output_rotation(self):
        from truth603q import pack
        for k in range(40):
            payload = '0000000000'+f'{1<<(39-k):010x}'
            self.assertEqual(pack(payload,1),1<<((k-6)%40))
        with self.assertRaises(AssertionError):
            pack('0011',0)
