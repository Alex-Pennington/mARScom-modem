# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
import unittest

import cw64
import cw64_transfer as tr


class Transfer(unittest.TestCase):
    def test_disjoint(self):
        rows = list(tr.roster())
        self.assertEqual(len(set(rows)), 20)
        self.assertFalse({n for n, _, _ in rows} & {n for n, _, _ in cw64.roster()})
        self.assertTrue(all(x[2] != y[2] for x, y in zip(rows[::2], rows[1::2])))

    def test_missing_tail(self):
        self.assertEqual(tr.adjust(None, None, None, None, None, None), (None, []))
        frame = ((0, 0), (0, 1), None)
        self.assertEqual(tr.adjust(frame, None, (0, 0), None, None, None), (frame, []))

    def test_no_credit_without_conflict(self):
        e = Counter(inputs=8, accurate=8, swept_folds=8, bypass_folds=8)
        f = Counter(clean_checked=2, frames=8, four_words=8, adjusted_word=8, adjusted_exact=8)
        self.assertEqual(tr.decision(e, f), 'inconclusive')
        f.update(conflict=1, correct_support=1)
        self.assertEqual(tr.decision(e, f), 'supported offline only')
        for key in ('unstable', 'control_end', 'adjusted_bad_end', 'adjusted_lost', 'false_support'):
            self.assertEqual(tr.decision(e, f+Counter({key: 1})), 'reject')
