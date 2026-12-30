# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from echo604as import distinct


class Distinction(unittest.TestCase):
    def test_echo(self):
        for word in (1,2,3):
            self.assertFalse(distinct(1,2,word,word,3))

    def test_agreement(self):
        self.assertFalse(distinct(1,2,4,5,3))
        self.assertTrue(distinct(1,2,4,4,3))
        self.assertTrue(distinct(1,1,4,4,3))
