# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import sets604jv as s


class Sets(TestCase):
    def test_distinct(self):
        groups = [(1, 2), (1, 3), (1, 4), (2, 3)]
        calls = []

        def solve(ids):
            calls.append(ids)
            return ([(1,)], None) if 1 in ids else (None, [1])

        rows = list(s.classify(groups, (2, 3), solve))
        self.assertEqual(calls, [(1, 2)])
        self.assertEqual([r[1] for r in rows], ['excluded', 'pruned', 'pruned'])
        other = list(s.classify([(1, 2), (2, 3)], (1, 2), solve))
        self.assertEqual(other, [((2, 3), 'witness', [1])])

    def test_protect_known(self):
        for bad in [([(1,)], None), ([(3,)], [1]), ([], None), ([(4,)], None)]:
            with self.assertRaises(ValueError):
                list(s.classify([(1, 2), (1, 3)], (1, 2), lambda ids: bad))

    def test_incomplete(self):
        for bad in [[], [(1, 2)]*2, [(1, 2), (1,)], [(1, 2), (4, 3)]]:
            with self.assertRaises(ValueError):
                list(s.classify(bad, (1, 2), None))
