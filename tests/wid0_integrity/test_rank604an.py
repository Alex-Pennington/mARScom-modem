# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from unittest.mock import patch
from rank604an import inspect


class RankAudit(unittest.TestCase):
    def setUp(self):
        self.log = ['Soft 0 11'+' 0x1p-2'*80,'Coherent 0 '+' '.join(map(str,range(1536)))]

    def test_last_and_outside(self):
        with patch('rank604an.count',return_value=24):
            self.assertEqual(inspect(self.log,0,0,47,1),24)
            with self.assertRaises(AssertionError):
                inspect(self.log,0,0,46,1)
        with patch('rank604an.count',return_value=25):
            self.assertEqual(inspect(self.log,0,0,1900,1),25)
            with self.assertRaises(AssertionError):
                inspect(self.log,0,0,47,1)

    def test_mapping(self):
        self.log[0] = self.log[0].replace(' 11 ',' 13 ')
        with self.assertRaises(AssertionError):
            inspect(self.log,0,0,0,1)
