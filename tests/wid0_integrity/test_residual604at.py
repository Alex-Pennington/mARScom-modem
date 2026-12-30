# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from residual604at import mismatches


class PayloadAudit(unittest.TestCase):
    def test_two_words(self):
        row = [[], '00'*10, [[1,1,1,80,'01'+'00'*4+'83'+'00'*4],[]]]
        self.assertEqual(mismatches(row),{0:1,1:3})

    def test_partial(self):
        row = [[], '00'*6, [[1,1,1,48,'00'*6],[]]]
        with self.assertRaises(AssertionError):
            mismatches(row)
