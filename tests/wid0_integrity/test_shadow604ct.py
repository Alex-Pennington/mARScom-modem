# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from shadow604ct import check, np
from parent604cn import expand


class TestShadow(unittest.TestCase):
    def fixture(self, truth_score, neighbor_score):
        winner = (1 << 23)-1
        pool = [winner]*8 + [2047]*56 + [127]*1473
        # Truth is zero. At low rank its single-bit neighbor is never visited.
        q = dict.fromkeys([*pool, 0, *expand([winner, 0])], 0.)
        q.update({winner: 4., 2047: 2., 127: 1., 0: truth_score, 1: neighbor_score})
        return dict(target=0, winner=winner, pool=np.array(pool),
                    ids=np.array(list(q)), scores=np.array(list(q.values()))[:, None])

    def test_higher_native(self):
        self.assertEqual(check(self.fixture(3., 6.)), (1, 0, False, True, True))

    def test_new_rival(self):
        self.assertEqual(check(self.fixture(5., 6.)), (0, 1, False, False, False))

    def test_reference_wins(self):
        self.assertEqual(check(self.fixture(5., 3.)), (0, 0, True, False, False))
