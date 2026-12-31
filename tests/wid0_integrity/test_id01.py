# SPDX-License-Identifier: GPL-3.0-or-later
from contextlib import redirect_stdout
from io import StringIO
import unittest

import id01 as p


def rows():
    for i, (seed, mode, order) in enumerate(p.roster(p.BASE)):
        n = 15-seed%2
        truth = '61'*n
        lines = [truth]
        for arm in order:
            if mode == 'null':
                lines.append(f'{arm} 100 10 0 0 1 1 1 0 1 1 1 1 0 0 7 0 0 -1 0 -')
                continue
            w, il = p.MODES[mode]
            raw = {(0, 1): 17, (1, 0): 66, (1, 1): 83}[w, il]
            mask = {'one': 1, 'three': 7}.get(mode, 0) if arm == '1' else 0
            v = 1 if mode == 'one' else 3
            lines.append(f'{arm} 100 10 {mask} {raw} {v} 1 {v} 1 0 1 1 1 {w} {il} 7 1 1 {8*n} 4 {truth}')
        yield [seed, mode, order, f'{i:064x}', lines]


class Admission(unittest.TestCase):
    def score(self, recs):
        with redirect_stdout(StringIO()):
            return p.audit(recs)

    def test_distinct(self):
        r = self.score(rows())
        self.assertEqual((r['selected']['valid'], r['selected']['defined']), (1, 0))
        self.assertEqual((r['one']['mask_loss'], r['three']['mask_loss']), (4, 0))
        self.assertEqual((r['us']['il_loss'], r['other']['il_loss']), (4, 0))

    def test_tampering(self):
        for i, j, val in [(0, 8, '1'), (0, 9, '0'), (0, 16, '1'), (1, 4, '16'),
                          (1, 3, '1'), (1, 18, '112'), (1, 20, '62'*15)]:
            r = list(rows())
            line = r[i][4][1].split()
            line[j] = val
            r[i][4][1] = ' '.join(line)
            with self.assertRaises(ValueError):
                self.score(r)

    def test_coverage(self):
        r = list(rows())
        with self.assertRaises(ValueError):
            self.score(r[1:])
        r[1][3] = r[2][3]
        with self.assertRaises(ValueError):
            self.score(r)
