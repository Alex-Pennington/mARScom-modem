# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
import noise_cw01 as m


def panel():
    rows = []
    for i, key in enumerate(m.cases()):
        arms = []
        for j in (0, 1):
            lock = int(j or key[1] == 'null')
            hz = 500000 if j and key[1] == 'nullcw' else 0
            arms.append([[lock, 0, 0, -1, 0, 0, 0, 0, 42, 42, 0, 0, 1234],
                         '', [hz, 0, -1, -1, 0]])
        rows.append([key, f'{i:064x}', 'ab'*(15-key[0]%2), arms])
    return rows


class NoiseTest(unittest.TestCase):
    def test_same_lock_distinct_votes(self):
        rows = panel()
        rows[1][3][1][2][2:] = [2, 0, 1]
        r, bad = m.summary(rows)
        self.assertEqual((r['plain_stock_trial_101'], r['extra'], r['new_vote'], bad), (8, 0, 1, []))

    def test_any_checksum_or_delivery(self):
        rows = panel()
        rows[1][3][1][2][1:] = [1, 2, 0, 1]
        rows[3][3][0][0][4] = 1
        rows[5][3][1][1] = 'aa'
        rows[7][3][1][0][2] = 1
        self.assertEqual(len(m.summary(rows)[1]), 4)

    def test_missing_control_duplicate_and_activation(self):
        rows = panel()
        with self.assertRaises(ValueError):
            m.summary(rows[:-1])
        with self.assertRaises(ValueError):
            m.summary(rows[1:]+[rows[0]])
        rows[0][1] = rows[1][1]
        with self.assertRaises(ValueError):
            m.summary(rows)
        rows = panel()
        rows[0][3][1][2][0] = 400000
        with self.assertRaises(ValueError):
            m.summary(rows)

    def test_excess_lock(self):
        rows = panel()
        for arm in rows[0][3]:
            arm[0][0] = 0
        self.assertEqual(m.summary(rows)[0]['extra'], 1)
