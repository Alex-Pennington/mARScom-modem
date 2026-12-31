# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter, defaultdict
import unittest

import flank607 as f
import interior606


def row(old, new, left=5, right=5):
    truth = '00'*15
    base = [1, 1, 1, 120, 4, 0, 0, 0, 10, 12, 0, 0, 200]
    a = [base, old, [1, 1, 0, 0, 0, 0, 0]]
    search, edit = int(left == right != 0), int(old != new)
    b = [base[:5]+[search, edit]+base[7:], new, [1, 1, left, right, search, edit, edit]]
    return [[26123300, 'half', '01'], 'ab'*32, truth, [a, b]]


class TestFlank(unittest.TestCase):
    zero = '00'*15
    bad = '00'*5+'ff'+'00'*9

    def test_cases(self):
        cases = list(f.cases())
        self.assertEqual(len(cases), 40)
        self.assertEqual({x[0] for x in cases}, set(range(26123300, 26123316)))
        self.assertTrue({x[0] for x in cases}.isdisjoint(
            x[0] for old in [f.baseline, interior606] for x in old.cases()))
        for i in range(8):
            ring = cases[4*i:4*i+4]
            self.assertEqual({r[0] for r in ring}, {26123300+i})
            self.assertEqual([r[1] for r in ring], ['half', 'dual', 'singleDip', 'single'])
        self.assertEqual(Counter(x[1] for x in cases[32:]), {'clean': 4, 'null': 4})
        self.assertEqual(Counter(x[1] for x in cases if x[2] == '01'),
                         Counter(x[1] for x in cases if x[2] == '10'))

    def test_signed_agreement(self):
        for i in (-7, -5, 0, 4, 6):
            for j in (-7, -5, 0, 4, 6):
                pair, c = f.evaluate(row(self.zero, self.zero, i, j))
                self.assertEqual(pair, 'EE')
                self.assertEqual(c['exposed_exact'], int(i == j != 0))
        with self.assertRaisesRegex(ValueError, 'neighbors'):
            f.evaluate(row(self.zero, self.zero, 8, 8))

    def test_damage(self):
        self.assertEqual(f.evaluate(row(self.bad, self.zero))[0], 'WE')
        self.assertEqual(f.evaluate(row(self.zero, self.bad))[0], 'EW')
        self.assertEqual(f.evaluate(row(self.bad, self.bad.replace('ff', '11')))[1]['wrong_change'], 1)
        for pos in (0, 4, 10, 14):
            with self.assertRaisesRegex(ValueError, 'outside'):
                f.evaluate(row(self.zero, '00'*pos+'01'+'00'*(14-pos)))
        with self.assertRaisesRegex(ValueError, 'earlier marker'):
            f.evaluate(row(self.zero, '00'*5+'4b65a5b2'+'00'*6))

    def test_drift(self):
        for j in range(8):
            r = row(self.bad, self.zero)
            r[3][1][0][j] += 1
            with self.assertRaises(ValueError):
                f.evaluate(r)
        r = row(self.bad, self.zero)
        for arm in r[3]:
            arm[0][2:4] = [0, -1]
        with self.assertRaisesRegex(ValueError, 'endpoint'):
            f.evaluate(r)

    def test_gate(self):
        p = dict(signal=Counter(EE=35, WE=1), null=Counter(MM=4), clean=Counter(EE=4))
        c = defaultdict(Counter)
        self.assertIn('inconclusive', f.decision(p, c))
        c['all']['searches'] = 2
        self.assertIn('inconclusive', f.decision(p, c))
        c['signal']['exposed_exact'] = 1
        self.assertEqual(f.decision(p, c), 'preliminary pass')
        for key, field in [('single', 'searches'), ('singleDip', 'searches'), ('all', 'wrong_change')]:
            c[key][field] = 1
            self.assertIn('reject', f.decision(p, c))
            c[key][field] = 0
        p['signal'] = Counter(EE=34, WE=1, EW=1)
        self.assertIn('reject', f.decision(p, c))


if __name__ == '__main__':
    unittest.main()
