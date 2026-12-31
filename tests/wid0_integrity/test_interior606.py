# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
import unittest

import final605
import interior606 as study
from test_final605 import pair


class TestInterior(unittest.TestCase):
    def test_design(self):
        cases = list(study.cases())
        self.assertEqual(set(x[0] for x in cases), set(range(26123200, 26123224)))
        self.assertFalse({x[0] for x in cases} & {x[0] for x in final605.cases()})
        self.assertEqual(Counter((mode, study.delay(seed)) for seed, mode, _ in cases),
                         {('half', .5): 8, ('dual', .5): 8, ('dip18', 2): 8,
                          ('dual', 2): 8, ('clean', 2): 4, ('null', 2): 4})
        for i in range(0, 32, 2):
            a, b = cases[i:i+2]
            self.assertEqual((a[0], b[1], a[2]), (b[0], 'dual', b[2][::-1]))

    def test_center_and_neighbor(self):
        for mask in range(8):
            row = pair(old='00'*5+'ff'*5+'00'*5, votes=mask)
            if mask in (3, 6, 7):
                self.assertEqual(study.evaluate(row)[0], 'WE')
            else:
                with self.assertRaisesRegex(ValueError, 'illegal edit'):
                    study.evaluate(row)

    def test_boundaries(self):
        for i in (0, 4, 5, 9, 10, 14):
            row = pair(old='00'*i+'01'+'00'*(14-i), votes=3)
            if 5 <= i < 10:
                self.assertEqual(study.evaluate(row)[0], 'WE')
            else:
                with self.assertRaisesRegex(ValueError, 'outside interior'):
                    study.evaluate(row)

    def test_exact_loss_wrong_rewrite_and_wrong_introduction(self):
        msg = '00'*6+'ff'+'00'*8
        zero = '00'*15
        self.assertEqual(study.evaluate(pair(zero, msg, 6))[0], 'EW')
        self.assertEqual(study.evaluate(pair(msg, msg.replace('ff', 'aa'), 7))[0], 'WW')
        self.assertEqual(study.evaluate(pair(zero, zero, 5))[0], 'EE')

    def test_multiple_replacements(self):
        r = pair(votes=3)
        for a in r[3]:
            a[0][5:7] = [2, 2]
        with self.assertRaisesRegex(ValueError, 'one interior'):
            study.evaluate(r)

    def test_earlier_marker(self):
        r = pair(old='00'*15, new='00'*5+'4b65a5b2'+'00'*6, votes=7)
        with self.assertRaisesRegex(ValueError, 'earlier marker'):
            study.evaluate(r)


if __name__ == '__main__':
    unittest.main()
