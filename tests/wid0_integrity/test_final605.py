# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
import unittest

import final605 as f
from locate605 import position


def pair(old='00'*14+'ff', new='00'*15, votes=2):
    counts = [1, 1, 1, 120, 4, 1, 1, 0, 10, 11, 5, 0, 1024]
    a = [counts, old, [1, -1, 1]]
    b = [counts.copy(), new, [1, votes, 1]]
    b[0][7] = int(old != new)
    return [[26123110, 'dip18', '01'], 'a'*64, '00'*15, [a, b]]


class TestFinal(unittest.TestCase):
    def test_design(self):
        cases = list(f.cases())
        self.assertEqual(len(cases), 40)
        self.assertEqual(set(x[0] for x in cases), set(range(26123100, 26123124)))
        for i in range(0, 32, 2):
            a, b = cases[i:i+2]
            self.assertEqual((a[0], b[1], a[2]), (b[0], 'dual', b[2][::-1]))
        sizes = Counter((mode, order) for _, mode, order in cases)
        for mode, n in [('clean', 2), ('null', 2), ('dip15', 4), ('dip18', 4), ('dual', 8)]:
            for order in ('01', '10'):
                self.assertEqual(sizes[mode, order], n)

    def test_gain_loss_and_preserved_repair(self):
        self.assertEqual(f.evaluate(pair()), ('WE', [1, 1, 1, 1, 0, 1, 1, 10, 10]))
        self.assertEqual(f.evaluate(pair('00'*15, '00'*14+'01'))[0], 'EW')
        self.assertEqual(f.evaluate(pair('00'*15, votes=1)), ('EE', [1, 1, 1, 1, 1, 0, 0, 10, 10]))

    def test_reject_out_of_scope(self):
        with self.assertRaisesRegex(ValueError, 'earlier bytes'):
            f.evaluate(pair('ff'+'00'*14))
        with self.assertRaisesRegex(ValueError, 'earlier marker'):
            f.evaluate(pair(new='00'*10+'4b65a5b200'))
        for vote in (-1, 0, 1, 4):
            with self.assertRaises(ValueError):
                f.evaluate(pair(votes=vote))

    def test_endpoint(self):
        for k in range(8):
            r = pair()
            r[3][1][0][k] += 1
            with self.assertRaises(ValueError):
                f.evaluate(r)

    def test_missing_and_null(self):
        r = pair()
        self.assertEqual(f.label('null', r[2], r[3][1]), 'W')
        for a in r[3]:
            a[0][2:4] = [0, -1]
            a[2] = [0, -1, 0]
        with self.assertRaisesRegex(ValueError, 'incomplete'):
            f.evaluate(r)
        self.assertEqual(f.fragment('00'*14, '00'*10), (10, 0, 0, 8))
        self.assertEqual(f.fragment('00'*14, '00'*13+'ff4a65a5b20000'), (20, 8, 1, 0))

    def test_positions(self):
        for idx, label in [([4], 'first'), ([5, 9], 'interior'), ([10], 'last'),
                           ([1, 14], 'multiple'), ([], None)]:
            buf = bytearray(15)
            for i in idx:
                buf[i] = 1
            _, _, t, arms = pair(old=buf.hex())
            row = [[], t, [a+[b] for a, b, _ in arms]]
            if label:
                self.assertEqual(position(row), label)
            else:
                with self.assertRaises(ValueError):
                    position(row)


if __name__ == '__main__':
    unittest.main()
