# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import two604kx as x


class Two(TestCase):
    def test_identity_uses_words(self):
        before = {366: [7], 1500: [1, 2, 3, 4, 5]}
        after = {366: [1, 2, 7], 1500: list(range(13))}
        after[1500][5:7] = [3, 4]
        x.identity(before, after)
        after[1500][5:7] = [4, 3]
        with self.assertRaisesRegex(ValueError, 'identity'):
            x.identity(before, after)

    def test_product_only_within_group(self):
        a, b = (1, 2), (2, 3)
        rows = [((ids, i, v), 'unprotected', None) for ids, i, v in
                [(a, 366, 1), (b, 366, 2), (a, 1500, 3), (a, 1500, 4)]]
        rows.append(((b, 1500, 4), 'reused', [1]))
        self.assertEqual(x.simultaneous([a, b], rows),
                         [(a, 366, 1, 1500, 3), (a, 366, 1, 1500, 4)])

    def test_disjoint_credits(self):
        plan = x.assignments(list(range(185)))
        self.assertEqual(set(plan), {38, 111, 113, 116, 178})
        self.assertEqual(len({i for pair in plan[116] for i in pair}), 4)

    def test_reset_changes_only_one_digit(self):
        seen = []

        def rank(key, z):
            seen.append(z)
            return ((1, 2), 7, 291, (366, 1500) if z[24] else (366,)), (True, z[24] != 0)
        z = list(range(40))
        self.assertEqual(x.reset((1, 2), z, None, rank, True), (7, 291, (7, 291)))
        self.assertEqual([i for i in range(40) if seen[0][i] != seen[1][i]], [24])
        self.assertEqual(z[24], 24)
        with self.assertRaisesRegex(ValueError, 'reset'):
            x.reset((1, 2), z, None, rank, False)

    def test_actual_set_and_both_margins(self):
        for a, signs in [((1, 2), (True, True)), ((1, 2, 3), (False, True))]:
            with self.assertRaisesRegex(ValueError, 'displacement'):
                x.reset((1, 2, 3), [0]*40, None, lambda *args: ((a, 7, 29, x.FIRST), signs), False)

    def test_no_artificial_pair_at_zero(self):
        def rank(key, z):
            return ((1, 2), 7, 9, x.FIRST), (True, True)
        self.assertEqual(x.reset((1, 2), [0]*40, None, rank, False), (7, 9, None))
        with self.assertRaisesRegex(ValueError, 'unchanged'):
            x.reset((1, 2), [0]*40, None, rank, True)

    def test_duplicate_keys(self):
        key = ((1, 2), 366, 1, 1500, 2)
        with self.assertRaisesRegex(ValueError, 'coverage'):
            x.audit([], {}, [key]*41, [(key, 'excluded', None)]*41, None)
