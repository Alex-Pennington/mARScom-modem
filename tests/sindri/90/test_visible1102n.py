# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from contextlib import redirect_stdout
from io import StringIO
from types import SimpleNamespace

import numpy as np
import visible1102n as n


def fixture():
    # Build the 40-row permutation by writing the matrix directly.
    a = np.empty((40, 18), int)
    for i in range(720):
        a[i*9 % 40, i//40] = i
    return SimpleNamespace(block_layout=lambda m: (360, 36), TAIL=2, CODE_WEIGHT=10,
                           REPEAT={'600': 1}, POLY=(91, 121), fetch_order=lambda m:
                           np.array([a[r, (c+r) % 18] for c in range(18) for r in range(40)]))


class Visibility(unittest.TestCase):
    def test_counts(self):
        low, cases, histogram = n.layout(fixture())
        self.assertEqual((low, len(cases)), (6, 13))
        self.assertEqual(dict(histogram), {6: 3, 7: 9, 8: 45, 9: 69, 10: 228})
        self.assertEqual([x[2] for x in cases[1:4]], [258, 336, 7])

    def test_scope(self):
        rc = fixture()
        rows = [[n.FIRST+i, f'{i:064x}', lab, b, bit,
                 {w: ['content wrong', 0, False, 1] for w in ('10', '6')}]
                for i in range(9) for lab, b, bit, _ in n.layout(rc)[1]]
        rows[1][-1]['10'] = ['content not verifiable', 33, False, 2]
        with redirect_stdout(StringIO()):
            self.assertEqual(n.audit(rc, rows)[0][n.FIRST, '10']['bad_partial'], 1)
            for bad in (rows[:-1], rows+rows[:1], rows[::-1]):
                with self.assertRaises(ValueError):
                    n.audit(rc, bad)
            rows[1][-1]['10'][2] = True
            with self.assertRaises(ValueError):
                n.audit(rc, rows)
