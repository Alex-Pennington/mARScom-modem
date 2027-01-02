# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import cw60
import cw60_logic
from cw60_audit import contrast


def fixture():
    # Only timing moves the hard decision. The sample tail still moves soft evidence.
    return [f'mix60 {i} {int(bool(i & 2))} 28 .5 {i} {15-i}' for i in range(16)]


def parse(rows):
    return cw60.matrix(iter(rows), (0, .5), (1, .5), 28)


class Boundary(unittest.TestCase):
    def test_disjoint_pairs(self):
        cases = set(cw60.roster())
        self.assertEqual(len(cases), 40)
        for n, m, first in cases:
            self.assertIn(n, (26142804, 26142805, 26142904, 26142905))
            self.assertIn((n ^ 1, m, first ^ 1), cases)

    def test_timing_only(self):
        out = cw60.effects(parse(fixture()))
        self.assertEqual(out['tail_soft'], 1)
        self.assertEqual(out['state_sufficient'], 1)
        for key in cw60.FACTORS:
            for how in ('_alone', '_omit', '_conditional', '_sufficient'):
                self.assertEqual(out[key+how], int(key == 'timing'))

    def test_joint_requirement(self):
        rows = [s.split() for s in fixture()]
        for i, row in enumerate(rows):
            row[2] = str(int(i & 9 == 9))
        out = cw60.effects(parse([' '.join(row) for row in rows]))
        self.assertFalse(out['state_sufficient'])
        for key in cw60.FACTORS:
            self.assertFalse(out[key+'_alone'])
            self.assertEqual(out[key+'_omit'], int(key in ('rake', 'tail')))

    def test_coverage_and_anchors(self):
        for i, k, value in [(0, 2, '1'), (0, 3, '27'), (0, 4, '.51'), (0, 5, '1e-18'),
                            (15, 2, '0'), (15, 6, '.01'), (4, 1, '5'), (1, 3, '129'),
                            (5, 2, '-1'), (7, 2, str(1 << 40)), (3, 5, 'nan'),
                            (9, 4, 'inf'), (2, 5, '0')]:
            rows = fixture()
            r = rows[i].split()
            r[k] = value
            rows[i] = ' '.join(r)
            with self.assertRaises(ValueError):
                parse(rows)
        for i in range(16):
            rows = fixture()
            del rows[i]
            with self.assertRaises(ValueError):
                parse(rows)

    def test_reference_from_receiver(self):
        rows = ['0 .44 1 0 20 21 22']*3 + ['1 .43 1 0 24 25 26']*3
        cw60.agree(rows, 0, 20, .44)
        cw60.agree(rows, 1, 24, .43)
        for args in [(0, 21, .44), (1, 20, .44), (2, 24, .43), (1, 24, .44)]:
            with self.assertRaises(ValueError):
                cw60.agree(rows, *args)

    def test_logic_controls(self):
        counts = cw60_logic.challenge()
        self.assertEqual(len(counts), 16)
        for (_, competing, group), hits in counts.items():
            self.assertEqual(hits, 40 if group == 'shared wrong' else 0)

    def test_logic_exhaustion_and_stages(self):
        rows = cw60_logic.example(14, 0, True, 3)
        self.assertEqual(cw60_logic.compare(rows), (True, True))
        for i, j in [(7, 8), (9, 11), (11, 5), (13, 4), (17, 6)]:
            bad = rows[:]
            fields = bad[i].split()
            fields[j] = str(int(fields[j]) ^ 1)
            bad[i] = ' '.join(fields)
            self.assertFalse(cw60_logic.compare(bad)[0])

    def test_edge_recount(self):
        report = contrast(fixture(), 0)
        self.assertEqual(report['edge_counts'], [0, 8, 0, 0])
        self.assertEqual(report['necessary'], [2])
        self.assertEqual(report['sufficient'], [2])
        with self.assertRaises(ValueError):
            contrast(fixture()+fixture()[:1], 0)

    def test_exposure(self):
        stock = '0 0 1 0 1 0 1 7 17 1 1 120 4 3 1 8832 nine-fixed 00'
        lines = ['reads', 'cost', stock, 'native60 0 .5 26', 'cost60 2 3000 1']
        logs = ['activity 7', 'scan 1']
        cw60.split((lines, logs), 31232)
        for size in (24192, 26752, 23232):
            with self.assertRaises(ValueError):
                cw60.split((lines, logs), size)
        with self.assertRaises(ValueError):
            cw60.split((lines, ['activity 1', 'scan 1']), 31232)
        for line in ['cost60 2 65537 1', 'cost60 -1 250 1', 'cost60 0 3000 0']:
            with self.assertRaises(ValueError):
                cw60.split((lines[:-1]+[line], logs), 31232)


if __name__ == '__main__':
    unittest.main()
