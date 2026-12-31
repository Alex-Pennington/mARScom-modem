# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter, defaultdict
import unittest

import common608 as f
import flank607
import interior606


def row(old, new):
    truth = '00'*15
    base = [1, 1, 1, 120, 4, 0, 0, 0, 10, 12, 0, 0, 200]
    edit = int(old != new)
    a = [base, old, [1, 0, 0, 0]]
    b = [base.copy(), new, [1, 1, edit, edit]]
    return [[26123500, 'half', '01'], 'ab'*32, truth, [a, b]]


class TestCommon(unittest.TestCase):
    zero = '00'*15
    bad = '00'*5+'ff'+'00'*9

    def test_cases(self):
        cases = list(f.cases())
        self.assertEqual(len(cases), 40)
        self.assertEqual({x[0] for x in cases}, set(range(26123500, 26123516)))
        self.assertTrue({x[0] for x in cases}.isdisjoint(
            x[0] for old in [flank607.baseline, interior606, flank607] for x in old.cases()))
        for i in range(8):
            ring = cases[4*i:4*i+4]
            self.assertEqual({r[0] for r in ring}, {26123500+i})
            self.assertEqual([r[1] for r in ring], ['half', 'dual', 'singleDip', 'single'])
        self.assertEqual(Counter(x[1] for x in cases[32:]), {'clean': 4, 'null': 4})
        self.assertEqual(Counter(x[1] for x in cases if x[2] == '01'),
                         Counter(x[1] for x in cases if x[2] == '10'))

    def test_agreement(self):
        r = row(self.bad, self.bad)
        r[3][1][2] = [1, 0, 0, 0]
        pair, c = f.evaluate(r)
        self.assertEqual((pair, c['eligible'], c['agreed']), ('WW', 1, 0))
        for flags in ([0, 1, 0, 0], [1, 0, 1, 0], [1, 1, 0, 1], [1, 1, 1, 1]):
            r[3][1][2] = flags
            with self.assertRaises(ValueError):
                f.evaluate(r)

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
        c['all']['eligible'] = 2
        self.assertIn('inconclusive', f.decision(p, c))
        c['signal']['exposed_exact'] = 1
        self.assertEqual(f.decision(p, c), 'preliminary pass')
        c['all']['wrong_change'] = 1
        self.assertIn('reject', f.decision(p, c))
        c['all']['wrong_change'] = 0
        p['signal'] = Counter(EE=34, WW=2)
        self.assertIn('no exact gain', f.decision(p, c))
        p['signal'] = Counter(EE=34, WE=1, EW=1)
        self.assertIn('reject', f.decision(p, c))


if __name__ == '__main__':
    unittest.main()
