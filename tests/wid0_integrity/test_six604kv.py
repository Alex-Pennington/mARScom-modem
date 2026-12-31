# SPDX-License-Identifier: GPL-3.0-or-later
from itertools import combinations
from unittest import TestCase
from unittest.mock import patch

import six604kv as v


class Six(TestCase):
    def setUp(self):
        self.groups = [()] * 358
        for i, a in zip(v.CHILDREN, combinations(v.TRIPLE, 6), strict=True):
            self.groups[i] = a
        self.groups[:28] = combinations(v.k.PARENT, 6)
        self.sevens = [()] * 125 + [v.TRIPLE]

    def test_parent_identity(self):
        v.project(self.sevens, self.groups)
        for n in (1, 314):
            with self.assertRaises(ValueError):
                v.project(self.sevens, self.groups[:n]+[()]+self.groups[n+1:])

    def test_wire_margin_matches_vector_scorer(self):
        soft = [i*i - 10*i + 7 for i in range(80)]
        for x, y in [(12345, 678), (0, 2**39), (123, 123)]:
            a, b = v.q.cube.signs([x, y])
            expected = sum(int(d)*s for d, s in zip(a-b, soft, strict=True))
            self.assertEqual(v.margin(x, y, soft), expected)
        with self.assertRaises(ValueError):
            v.margin(1, 2, soft[:-1])

    def test_containment_is_word_specific(self):
        rows = [((v.k.PARENT[:-1], 1448, 0), 'excluded', [(1, 125, 2, 3)])]
        checked = []
        with self.assertRaisesRegex(ValueError, 'coverage'):
            v.missing(range(96), rows, [], lambda a, w, z: checked.append((a, w)))
        self.assertEqual(checked, [(a, 0) for a in self.groups[:28] if 125 in a])

    def test_results_must_match_keys_and_status(self):
        words = list(range(96))
        pending = [(self.groups[0], 35)]
        for rows in ([], [(pending[0], 'open', None)], [((self.groups[0], 34), 'excluded', [])],
                     [(pending[0], 'witness', [1]*40)]):
            with self.assertRaises(ValueError):
                v.check_gaps(self.groups, words, pending, rows, None, None)

    def test_one_word_cannot_cover_a_different_group(self):
        for n in v.LIMITS:
            self.groups[n] = (n,)
        pending = [(self.groups[n], 35) for n in v.LIMITS]
        rows = [(key, 'witness', [0]*40) for key in pending]

        def check(out):
            v.check_gaps(self.groups, range(96), pending, out, None, lambda *args: (7, 8))
        check(rows)
        with self.assertRaises(ValueError):
            check(rows[:2]+[rows[1]])

    def test_upper_control_requires_all_named_paths_and_retained_vote(self):
        def solve(ids, band, word):
            if word is not None and band is high:
                return 'excluded', [1]
            return 'witness', [0]*40
        a = self.groups[314]
        high = object()
        for actual, lost, ok in [(a, (), True), (a[:-1], (), False), (a, (1448,), False)]:
            with (patch.object(v, 'LIMITS', {314: 31}),
                  patch.object(v.k.r, 'band', side_effect=[None, high, None]),
                  patch.object(v, 'displaced', return_value=(7, 12)), patch.object(v.q, 'confirm')):
                def check():
                    v.bracket(None, None, 1, self.groups, 2, solve, lambda *x: (actual, 9, 10, lost))
                if ok:
                    check()
                else:
                    with self.assertRaisesRegex(ValueError, 'upper control'):
                        check()

    def test_group_120_records_extra_path_identity(self):
        a = (125, 253, 407, 547, 644, 974)
        self.groups[120] = a
        for seventh in (1315, 999):
            with (patch.object(v, 'LIMITS', {120: 20}),
                  patch.object(v, 'displaced', return_value=(7, 12)), patch.object(v.q, 'confirm')):
                outcomes = iter([('witness', [0]*40), ('excluded', [1]), ('witness', [0]*40)])

                def check():
                    v.bracket(None, None, 1, self.groups, 2, lambda *args: next(outcomes),
                              lambda *args: (a+(seventh,), 9, 10, ()))
                if seventh == 1315:
                    check()
                else:
                    with self.assertRaisesRegex(ValueError, 'extra'):
                        check()
