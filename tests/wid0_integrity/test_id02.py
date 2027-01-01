# SPDX-License-Identifier: GPL-3.0-or-later
import contextlib
import io
import unittest

import id02


class ID02(unittest.TestCase):
    def check_case(self, mode, row, status='1 1925', seed=26125900, probes=None):
        data = ['41'*15+' 31232 .56 31434 '+status+' .56 1 2 3', row]
        prior = [None, seed, mode, id02.RETAINED, data]
        with contextlib.redirect_stdout(io.StringIO()):
            return id02.audit(seed, mode, id02.RETAINED, data, probes or [], prior)

    def test_correct_mode_and_end(self):
        for wid, mode in enumerate(('dual', 'other')):
            row = f'0 0 1 1925 1 {wid} 1 7 83 1 1 120 4 3 1 8837 nine-fixed '+'41'*15
            self.assertEqual(self.check_case(mode, row), [1, 2, 3])
            for other in (row[:-2]+'40', row.replace('120', '119'),
                          row.replace(f'1925 1 {wid}', f'1925 1 {1-wid}')):
                with self.assertRaises(ValueError):
                    self.check_case(mode, other)
            for st in ('0 -1', '1 1924', '2 1925'):
                with self.assertRaises(ValueError):
                    self.check_case(mode, row, st)

    def test_noise_boundaries(self):
        row = '0 0 1 10826 1 3 2 7 231 1 0 -1 0 1 1 31305 single-fixed -'
        self.check_case('null', row, '0 -1', 26125800, [1])
        for other, status, rec in [(row, '1 10826', [1]), (row, '2 10826', [1]),
                                   (row.replace('31305', '31231'), '0 -1', [1]),
                                   (row, '0 -1', [2]), (row[:-1]+'41', '0 -1', [1])]:
            with self.assertRaises(ValueError):
                self.check_case('null', other, status, 26125800, rec)
        with self.assertRaises(ValueError):
            self.check_case('null', row, '0 -1', 26125900, [1])
