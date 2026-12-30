# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from modes604ic import stability, roster


class Modes(unittest.TestCase):
    def rows(self, f):
        return [(i+1, ((i//24)<<34) | (i%24), *f(i)) for i in range(1536)]

    def test_one_state_changes_result(self):
        rows = self.rows(lambda i: (int(i < 769),)*2)
        modes, changed, choice = stability(rows)
        self.assertEqual(modes, (1, 1, 1))
        self.assertGreater(changed, 0)
        self.assertIsNone(choice)

    def test_disagreement_and_ties(self):
        for f in [lambda i: (0, 1), lambda i: (i%2, i%2)]:
            self.assertIsNone(stability(self.rows(f))[2])
        rows = self.rows(lambda i: (0, 0))
        self.assertEqual(stability(rows), ((0, 0, 0), 0, 0))
        with self.assertRaises(ValueError):
            stability(rows[1:] + rows[:1])

    def test_scope(self):
        ids = [(args[0], i) for _, args, indices in roster() for i in indices]
        self.assertEqual(len(ids), 18)
        self.assertEqual(len(set(ids)), 18)
