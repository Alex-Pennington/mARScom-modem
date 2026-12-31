# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
import unittest

import cw01_stock as m


class TestStock(unittest.TestCase):
    def test_roster(self):
        tasks = list(m.roster())
        self.assertEqual(len({t for t, s, k in tasks}), 121)
        chosen = [(s, k) for _, s, k in tasks if m.selected(s-26124300, k)]
        self.assertEqual(Counter(k for s, k in chosen),
                         dict(cw=7, dual=7, sweep=2, clean=1, null=8, nullcw=8))
        self.assertEqual({s for s, k in chosen if k == 'cw'}, {s for s, k in chosen if k == 'dual'})
        with self.assertRaises(ValueError):
            m.verify([])

    def test_misplaced_error_and_wrong_marker(self):
        t = '00'*15
        bad = '00'*5+'ffff1f'+'00'*7
        a = '0 0 1 1 0 1 1 1 120 4 22 44 '
        b = '1 1068790 1 1 0 1 1 1 120 4 23 43 '
        def run(x, y):
            return m.score(['cw-26124326', 26124326, 'cw', 'ab'*32, [t, x, y]])[1]
        self.assertEqual(run(a+bad, b+t), 'WE')
        for x, y in [(a+bad[10:]+bad[:10], b+t), (a+bad, b.replace('120', '112')+t),
                     (a+bad, b.replace('1068790', '0')+t), (b+t, a+bad)]:
            with self.assertRaises(ValueError):
                run(x, y)

    def test_noise_rejects_other_id_and_attempt(self):
        line = '0 0 1 0 -1 -1 0 0 -1 0 10 31 '
        self.assertEqual(m.arm(line, '0', b'', True)[0], 'M')
        for text in ['1 2 1 0', '0 -1 -1 1']:
            with self.assertRaises(ValueError):
                m.arm(line.replace('0 -1 -1 0', text), '0', b'', True)

    def test_intervals(self):
        r = m.stats()
        self.assertEqual(r['sign_p'], .015625)
        self.assertEqual([round(100*v, 1) for v in r['gain95']+r['loss95']], [9.3, 40., 0., 10.9])

    def test_shared_wid_never_passes_gate(self):
        row = ['null-26124336', 26124336, 'null', 'ab'*32,
               ['00'*15] + [f'{i} 0 1 1 12 3 0 0 -1 0 10 31 ' for i in '01']]
        with self.assertRaisesRegex(ValueError, 'noise escalation'):
            m.score(row)
        self.assertEqual(m.score(row, aggregate=True)[1], 'MM')
        with self.assertRaisesRegex(ValueError, 'noise escalation'):
            from unittest.mock import patch
            with patch.object(m, 'audit', return_value={'exceptions': [1]}):
                m.verify([])
