# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
import cw01_noise_trace as t
import cw01_extent as e


class TraceTests(unittest.TestCase):
    def row(self):
        lines = ['00'*14] + [f'{j} 0 1 1 2 3 1 0 -1 0 100 201 ' for j in '10']
        logs = [f'{j} 180 7 1 1 1 1 1 single-fixed no complete interleaver block' for j in '10']
        return [26124703, 'null', 'ab'*32, lines, logs]

    def test_attempt_is_not_a_delivery(self):
        rows = t.inspect_row(26124703, 'null', self.row())
        self.assertEqual([r['attempt'] for r in rows], [1, 1])
        self.assertFalse(any(r['size'] or r['blocks'] or r['eom'] for r in rows))

    def test_raw_parity_and_order(self):
        for bad in ['181 7', '180 9', '827 7']:
            r = self.row()
            r[-1][0] = r[-1][0].replace('180 7', bad)
            with self.assertRaises(ValueError):
                t.inspect_row(26124703, 'null', r)
        r = self.row()
        r[-1].reverse()
        with self.assertRaises(ValueError):
            t.inspect_row(26124703, 'null', r)

    def test_extent_and_identity(self):
        orig = self.row()
        row = self.row()
        row[2] = 'bb'*32
        logs = [f'extent {i} 32000 147200 .25 2400 3000' for i in '10']
        both = e.inspect(26124703, 'null', [row, logs, orig[2]], orig)
        self.assertEqual(both[0]['total_samples'], 147200)
        with self.assertRaises(ValueError):
            e.inspect(26124703, 'null', [row, logs, row[2]], orig)
        logs[1] = logs[1].replace('147200', '147201')
        with self.assertRaises(ValueError):
            e.inspect(26124703, 'null', [row, logs, orig[2]], orig)
