# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import nine604kc as c


class Nine(TestCase):
    def setUp(self):
        lengths = (1, 11, 8, 53, 25, 5, 42, 21, 6)
        self.found = {i: list(range(n)) for i, n in zip(c.w.WATCH, lengths)}
        self.rows = [((a, i, v), 'witness' if (i, v) == (748, 3) else 'excluded', [])
                     for a in c.w.SETS for i in c.w.WATCH for v in self.found[i]]

    def test_both_regions(self):
        events = c.events(self.found, self.rows)
        keys = list(c.g.obligations(events, dict.fromkeys(events, 904), {904: range(58)}, c.w.WATCH))
        self.assertEqual(len(set(keys)), 116)
        with self.assertRaises(ValueError):
            c.g.verify_joint(keys, [(key, 'excluded', []) for key in keys[:-1]])

    def test_changed_condition(self):
        for rows in [self.rows[1:], self.rows+self.rows[:1],
                     self.rows[:-1]+[(self.rows[-1][0], 'witness', [])]]:
            with self.assertRaises(ValueError):
                c.events(self.found, rows)

    def test_wrong_universe(self):
        with self.assertRaises(ValueError):
            c.classify(None, None, c.w.SETS[0], [], None)
