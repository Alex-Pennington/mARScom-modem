# SPDX-License-Identifier: GPL-3.0-or-later
"""Small synthetic controls. Rates are per input, including missing."""
from collections import Counter
import unittest
from transfer875 import excess, outcomes, primary


class Transfer(unittest.TestCase):
    def test_unequal_denominators(self):
        self.assertFalse(excess(Counter(WWW=3,EEE=5,MMM=56), Counter(WWW=2,EEE=10)))
        self.assertTrue(excess(Counter(WWW=1,MMM=2), Counter(WWW=2,EEE=8)))
        self.assertFalse(excess(Counter(WWW=1,MMM=3), Counter(WWW=2,EEE=6)))

    def test_policy(self):
        sample = Counter(EEE=3, WEE=5, EWW=1, MWM=2, WMW=4)
        self.assertEqual(outcomes(sample,0), (4,9,2))
        self.assertEqual(outcomes(sample,2), (8,5,2))

    def test_incomplete(self):
        with self.assertRaises(ValueError):
            primary('type,snr_db,other')
        with self.assertRaises(ValueError):
            excess(Counter(),Counter(WWW=1))
