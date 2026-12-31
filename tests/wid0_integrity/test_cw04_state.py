# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import cw04_state as s


class StateCheck(unittest.TestCase):
    def test_effects(self):
        def classify(values):
            return s.effect({divmod(i, 2): bytes([v])*5 for i, v in enumerate(values)})
        self.assertEqual(classify([1, 1, 1, 1]), 'invariant')
        self.assertEqual(classify([1, 1, 2, 2]), 'state')
        self.assertEqual(classify([1, 2, 1, 2]), 'buffer')
        self.assertEqual(classify([1, 2, 2, 2]), 'interaction')
        with self.assertRaises(ValueError):
            classify([1, 2, 3])

    def test_diagonals(self):
        base = []
        records = []
        for i in range(2):
            word = ('40' if i else '41')*5
            base.append(['41'*14, '0 0 1 1 0 1 1 0 -1 1 1 1 '+word, '7 3 1 1920 8832'])
            for j in range(2):
                records.append(f'{i} {j} 1 1 0 1 7 3 1 8832 19 0 -1 1 75 1 '+word)
        self.assertEqual(s.audit(26125607, base, records)[0], 'state')
        for new in (records[0], records[3][:-1]+'1', records[3].replace('8832', '8833'),
                    records[3].replace('0 -1', '1 112')):
            with self.assertRaises(ValueError):
                s.audit(26125607, base, records[:3]+[new])
        with self.assertRaises(ValueError):
            s.audit(26125607, base, records[:3])
