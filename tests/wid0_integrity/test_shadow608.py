# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
import unittest

from test_common608 import row
import shadow608 as s


class TestShadow(unittest.TestCase):
    truth = '00'*15
    wrong = '00'*5+'ff'+'00'*9

    def test_holdout(self):
        names = list(s.cases())
        self.assertEqual([x[0] for x in names], [x[0]+100 for x in s.base.cases()])
        self.assertEqual({x[0] for x in names}, set(range(26123600, 26123616)))
        self.assertEqual(len(names), 40)
        self.assertEqual(Counter(m for _, m, k in names if k == '01'),
                         Counter(m for _, m, k in names if k == '10'))

    def test_shadow_only(self):
        for got, key in [(self.truth, 'flagged_exact'), (self.wrong, 'flagged_wrong')]:
            r = row(got, got)
            r[3][1][2] = [1, 0, 0, 1]
            _, c = s.evaluate(r)
            self.assertEqual((c[key], c['edits'], c['safe_exact']), (1, 0, 0))
        r = row(self.truth, self.truth)
        r[3][1][2] = [1, 1, 1, 0]
        self.assertEqual(s.evaluate(r)[1]['safe_exact'], 1)

    def test_reject_changes(self):
        r = row(self.wrong, self.truth)
        r[3][1][2] = [1, 1, 1, 0]
        with self.assertRaisesRegex(ValueError, 'changed output'):
            s.evaluate(r)
        for flags in ([1, 0, 0, 0], [1, 1, 0, 1], [0, 0, 0, 1], [1, 0, 1, 1]):
            r = row(self.truth, self.truth)
            r[3][1][2] = flags
            with self.assertRaises(ValueError):
                s.evaluate(r)
        r = row(self.truth, self.truth)
        r[3][1][0][3] = 112
        with self.assertRaisesRegex(ValueError, 'endpoint'):
            s.evaluate(r)

    def test_limits(self):
        p = dict(signal=Counter(EE=32, WW=2, MM=2), null=Counter(MM=4), clean=Counter(EE=4))
        c = dict(signal=Counter(flagged_wrong=1, safe_exact=1))
        self.assertEqual(s.decision(p, c), 'shadow criterion met')
        for key in ('flagged_wrong', 'safe_exact'):
            c['signal'][key] = 0
            self.assertIn('park', s.decision(p, c))
            c['signal'][key] = 1
        c['signal']['flagged_exact'] = 1
        self.assertIn('reject', s.decision(p, c))
        p['null'] = Counter(MM=3, WW=1)
        self.assertIn('control', s.decision(p, c))
