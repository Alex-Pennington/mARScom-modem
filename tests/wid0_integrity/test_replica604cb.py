# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from replica604cb import grade


class ReplicaTest(unittest.TestCase):
    def test_prefix_comparison_requires_every_available_bit(self):
        t = '0'*30
        low = (1, 1, 0, -1, 2, 'a'*20)
        ok = (1, 1, 1, 120, 4, 'a'*20+'0'*10)
        self.assertTrue(grade(t, low, ok)[3])
        for changed in [ok[:-1]+('a'*10+'b'*20,), ok[:-1]+('a'*20,),
                        (1, 1, 1, 80, 4, ok[-1]), (1, 1, 0, -1, 3, ok[-1])]:
            self.assertFalse(grade(t, low, changed)[3])

    def test_no_attempt_or_clean_prefix(self):
        t = '0'*20
        for low in [(1, 0, 0, -1, 0, ''), (1, 1, 0, -1, 1, '0'*10)]:
            result = grade(t, low, (1, 1, 1, 80, 3, t))
            self.assertFalse(result[3])
            self.assertEqual(result[1], ('E', 80, 80, 0))
