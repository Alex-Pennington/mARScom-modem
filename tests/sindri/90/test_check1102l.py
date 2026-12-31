# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from check1102l import check_row
from controls1102l import check_clip
from verify1102l import expected, verify


class Coverage(unittest.TestCase):
    def test_unsupported(self):
        for r, truth, claim in [(('content ok', 2, True, None), b'ab', b'ac'),
                                 (('content not verifiable', 2, False, None), b'ab', b'ac'),
                                 (('content wrong', 0, False, None), b'ab', b'ab')]:
            with self.assertRaises(ValueError):
                check_row(r, truth, claim)

    def test_clip(self):
        payload = b'a'*90
        check_clip(('content not verifiable', 44, False, None), payload, payload)
        for n in (46, 90):
            with self.assertRaises(ValueError):
                check_clip(('content not verifiable', n, False, None), payload, payload)

    def test_grid(self):
        rows = [f'{k} {v}' for k, v in expected().items()]
        self.assertEqual(verify(rows), 36)
        for bad in (rows[:-1], rows+rows[:1], [rows[0].replace('1848', '0')]+rows[1:]):
            with self.assertRaises(ValueError):
                verify(bad)
