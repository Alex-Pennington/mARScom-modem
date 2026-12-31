# SPDX-License-Identifier: GPL-3.0-or-later
from contextlib import redirect_stdout
from io import StringIO
import unittest

import edge1102o as o


def rows():
    for j in range(len(o.DB)):
        for block in range(-1, 4):
            arm = ['content ok', 180, True, 12] if block < 0 else ['content wrong', 0, False, 12]
            yield [o.FIRST+j, f'{j:064x}', block, [[1., 2., 3.], [4., 5., 6.]], arm, arm.copy()]


class Edges(unittest.TestCase):
    def test_pairing(self):
        with redirect_stdout(StringIO()):
            o.score(list(rows()))
            for bad in [list(rows())[:-1], list(rows())[::-1]]:
                with self.assertRaises(ValueError):
                    o.score(bad)
            for i, value in [(1, 'a'*64), (3, [[1., 2., 3.], [4., 5., 9.]]),
                             (5, ['content wrong', 180, True, 12])]:
                bad = list(rows())
                bad[1][i] = value
                with self.assertRaises(ValueError):
                    o.score(bad)

    def test_incomplete_measurement(self):
        for invalid in [float('nan'), float('inf'), -1., 0.]:
            bad = list(rows())
            bad[0][3][1][0] = invalid
            with self.assertRaises(ValueError):
                o.score(bad)
