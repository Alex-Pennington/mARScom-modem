# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from unittest.mock import patch

import rival604kr as r


class Coverage(TestCase):
    def setUp(self):
        self.found = {i: list(range(n)) for i, n in zip(r.WATCH, r.COUNTS, strict=True)}
        self.reserve = {r.SPARE: list(range(426))}
        self.rows = [((a, i, v), 'witness' if (i, v) == (748, 6) else 'excluded', ())
                     for a in r.NINES for i in r.WATCH for v in self.found[i]]

    def test_coverage(self):
        expected = {(a, 748, 6, r.SPARE, w) for a in r.NINES for w in range(426)}
        self.assertEqual(set(r.obligations(self.found, self.rows, self.reserve)), expected)

    def test_stale_index(self):
        old = [(key, 'witness' if key[1:] == (748, 5) else 'excluded', ())
               for key, _, _ in self.rows]
        with self.assertRaisesRegex(ValueError, 'displacement'):
            r.obligations(self.found, old, self.reserve)

    def test_wrong_reserve(self):
        for n in (235, 425, 427):
            with self.assertRaisesRegex(ValueError, 'reserve'):
                r.obligations(self.found, self.rows, {r.SPARE: list(range(n))})

    def test_gap_or_positive_pair(self):
        for first in ('witness', 'open', None):
            def check(keys):
                rows = [(k, 'reused', ()) for k in keys[1:]]
                if first:
                    rows.append((keys[0], first, ()))
                return rows
            with self.assertRaises(ValueError):
                r.audit(self.found, self.rows, self.reserve, check, None)

    def test_controls(self):
        for s in [(9, 8, 90, (748,)), (9, 9, 9, (748, r.SPARE)), (8, 9, 10, (748,))]:
            with self.assertRaisesRegex(ValueError, 'witness'):
                r.audit(self.found, self.rows, self.reserve,
                        lambda keys: [(k, 'excluded', ()) for k in keys], lambda a, z: s)

    def test_full_forces_only_the_pair(self):
        with patch.object(r.p, 'ends', return_value=([0]*80, [1]*80)):
            a, b = r.band(1, 1, 1)(None, 0)
        self.assertEqual([i for i, x in enumerate(a) if x], [19, 48])
        self.assertEqual(b, [1]*80)

    def test_rational_scale_and_pair(self):
        with patch.object(r.p, 'ends', return_value=([-1]*80, [3]*80)):
            lo, hi = r.band(1, 4, 4)(None, 0)
            a, b = r.band(1, 1, 16)(None, 0)
        self.assertEqual(hi, [12]*80)
        for i in range(80):
            if i in (19, 48):
                self.assertEqual((lo[i], a[i], b[i]), (0, -12, -12))
            else:
                self.assertEqual((lo[i], a[i], b[i]), (-4, -16, 48))

    def test_invalid_interval(self):
        for bounds in [(2, 1, 4), (0, 5, 4), (0, 0, 0), (-1, 0, 1), (0.5, 1, 2)]:
            with self.assertRaises(ValueError):
                r.band(*bounds)

    def test_no_challenger_in_upper_proof(self):
        with self.assertRaisesRegex(ValueError, 'invalid exclusion'):
            r.controls(None, 1, lambda ids, d: ('excluded', [(1, 748, 3, 4)]), None)

    def test_restore_weight_on_both_groups(self):
        seen = []

        def score(ids, weights):
            seen.append(ids)
            self.assertEqual(weights, [0]*24 + [1 << 24] + [0]*15)
            return 9, 9, 11, (748,)

        def solve(ids, d):
            return ('excluded', []) if d == 4 else ('witness', [0]*40)

        with patch.object(r.p.k.c, 'conflict', side_effect=[(873, 974, 1010, 1315), (599,)]):
            r.controls(None, 1, solve, score)
        self.assertEqual(seen, list(r.NINES))

    def test_control_identity_is_separate_from_challenger_index(self):
        old, new = list(range(9)), [-1, *range(9)]
        rows = [((a, 748, 5), 'witness', [0]*40) for a in r.NINES]
        self.assertEqual(r.j.witness_digest(rows), r.j.witness_digest(rows[::-1]))
        with self.assertRaisesRegex(ValueError, 'historical'):
            r.identity(old, new, rows)
        with patch.object(r.j, 'witness_digest',
                          return_value='4499f98a38b5b846817bed896a9d46fd76f2207fd7b99253c4b49169beec2aff'):
            r.identity(old, new, rows)
            with self.assertRaises(ValueError):
                r.identity(old, [*old, -1], rows)
            rows[0][2][24] = 1
            with self.assertRaises(ValueError):
                r.identity(old, new, rows)
