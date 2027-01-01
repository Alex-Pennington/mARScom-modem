# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import cw40 as c


class OnePass(unittest.TestCase):
    def test_routes(self):
        for end, enabled in [(True, ('EE', 'WM')), (False, ('MM', 'ME'))]:
            for pair in ('EE', 'WM', 'WW', 'EW', 'ME', 'MM', 'MW', 'EM', 'WE'):
                if pair in enabled:
                    self.assertEqual(c.decision(end, not end, pair), pair)
                else:
                    with self.assertRaises(ValueError):
                        c.decision(end, not end, pair)
                with self.assertRaises(ValueError):
                    c.decision(end, end, pair)

    def test_selected(self):
        rows = {m: 'EE' for m in c.SELECTED}
        rows.update(combined='ME', briefdip='MM')
        self.assertTrue(c.matched(rows, True))
        self.assertFalse(c.matched(dict(rows, combined='MM'), True))
        with self.assertRaises(ValueError):
            c.matched(dict(rows, briefdip='ME'), True)
        self.assertEqual(len({v for x in c.SELECTED.values() for v in x}), 12)

    def test_disjoint(self):
        self.assertEqual(len(set(sum(c.GROUPS, ()))), 5)
        rows = {m: 'EE' for m in c.cw30.MODES}
        self.assertFalse(c.matched(rows))
        self.assertFalse(c.matched(dict(rows, briefdip='ME')))
        for pair in ('ME', 'WM'):
            gain = dict(rows, combined=pair)
            self.assertTrue(c.matched(gain))
            for mode in ('dual', 'dip', 'third'):
                self.assertFalse(c.matched(dict(gain, **{mode: 'MM'})))
        del rows['null']
        with self.assertRaises(ValueError):
            c.matched(rows)
