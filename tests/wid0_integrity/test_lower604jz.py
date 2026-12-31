# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import lower604jz as z


class Lower(TestCase):
    def test_census_guards(self):
        paths = tuple(range(19))
        for universe, conflicts in [(paths, [()]), (paths, [(1, 1)]), (paths, [(19,)]),
                                    (paths[::-1], []), (paths, [])]:
            with self.assertRaises(ValueError):
                list(z.candidates(universe, conflicts))

    def test_three_simultaneous(self):
        sets = [tuple(range(2000+i, 2006+i)) for i in range(299)]
        events = [(sets[i], 819, 1) for i in (50, 99, 257, 288)]
        events.extend([(sets[257], 845, 2), (sets[257], 1500, 3)])
        plan = z.replacements(6, sets, events)
        rivals = {1052: range(7), 904: range(8), 280: range(5)}
        self.assertEqual(len(z.small.match(z.y.WATCH[:6], events, plan, rivals)), 41)
        plan[events[-1]] = 1052
        with self.assertRaises(ValueError):
            z.small.match(z.y.WATCH[:6], events, plan, rivals)
        with self.assertRaises(ValueError):
            z.replacements(6, sets, events[:-1] + [(sets[258], 1500, 3)])

    def test_whole_screen(self):
        self.assertEqual(sum(j for _, _, j in z.EXPECTED.values()), 473)
        sets = [(i,) for i in range(19)]
        found = {366: [7]}
        rows = [((a, 366, 7), 'witness' if a[0] < 5 else 'excluded', []) for a in sets]
        self.assertEqual(z.obligations(1, sets, rows, None, found, None, None), [])
        with self.assertRaises(ValueError):
            z.obligations(1, sets, rows[:-1], None, found, None, None)
