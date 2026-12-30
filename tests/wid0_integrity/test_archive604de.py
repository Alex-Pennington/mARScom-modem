# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from archive604de import arguments, eligible


class TestArchive(unittest.TestCase):
    def test_bandpass_and_order(self):
        row = ([4802654, -3, 75, 20, .5, 0, 450, 2550, 'dual', '10'], 1)
        self.assertEqual(arguments(row)[7:], ['450', '2550', 'dual', 'both', '1'])

    def test_call_must_be_full(self):
        r = (1, 1, 1, 48, 2, '0'*12)
        self.assertTrue(eligible([r, r], 0))
        self.assertFalse(eligible([r, r], 1))

    def test_abstain(self):
        r = (1, 1, 1, 40, 2, '0'*10)
        for s in [(1, 1, 0, -1, 2, '0'*10), (1, 1, 1, 48, 2, '0'*12),
                  (1, 1, 1, 40, 2, '0'*9+'1')]:
            self.assertFalse(eligible([r, s], 0))
