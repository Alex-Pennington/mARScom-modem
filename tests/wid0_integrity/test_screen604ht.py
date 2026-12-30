# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from screen604ht import parse, assess, summarize, SELECTED, CASES
from screen604hs import PANEL, ORDER


def pair(a='ab', b='aa', eom=1):
    end = 8 if eom else -1
    return parse('aa\n'+''.join(f'{i} 1 1 {eom} {end} 1 2 3 4 {data}\n'
                               for i, data in enumerate([a, b])))


class Screen(unittest.TestCase):
    def test_panel(self):
        self.assertEqual(SELECTED, [(*PANEL[i][1], PANEL[i][0]) for i in ORDER])
        self.assertEqual(len({c[0] for c in SELECTED + CASES}), 15)
        self.assertRaises(ValueError, summarize, {})

    def test_delivery(self):
        self.assertEqual(assess(pair(), 'dual'), (1, 0))
        self.assertRaises(ValueError, assess, pair('aa', 'ab'), 'dual')
        self.assertRaises(ValueError, assess, pair('ab', 'ff'), 'dual')
        self.assertRaises(ValueError, assess, pair(), 'null')
        self.assertRaises(ValueError, assess, pair(), 'single')
        p = pair()
        p[1][0][3] = 7
        self.assertRaises(ValueError, assess, p, 'dual')

    def test_fragments(self):
        self.assertEqual(assess(pair('aa', 'aa', 0), 'dual'), (None, None))
        self.assertRaises(ValueError, assess, pair(eom=0), 'dual')
        self.assertRaises(ValueError, assess, pair('ab', 'ab', 0), 'null')
        self.assertEqual(assess(pair('', '', 0), 'null'), (None, None))

    def test_malformed(self):
        self.assertRaises(ValueError, pair, 'aaaa')
        self.assertRaises(ValueError, parse, 'aa\n0 1 1 0 -1 0 2 3 4')
