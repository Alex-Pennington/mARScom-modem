# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import numpy as np
from rivals603v import rivals, bounds, contributions, metric_table, score


class Bound(unittest.TestCase):
    def test_short(self):
        rng = np.random.default_rng(603)
        for soft in (np.zeros((16,2)),rng.integers(-4,5,(16,2)),rng.normal(size=(16,2))):
            table = metric_table(soft)
            for ref in (0,12837,24576,65535):
                state = ref>>10
                words = np.arange(1024)|(state<<10)
                costs = score(table,(words<<6)|state)
                expected = words[costs>costs[ref&1023]+1e-10]
                self.assertEqual(sorted(rivals(table,ref,1e-10)),expected.tolist())

    def test_bound(self):
        d = np.array([[4.,3,2,1],[1,1,0,-1],[1,-1,0,2]])
        self.assertEqual(bounds(d,0),(1,2,0))

    def test_contributions(self):
        rng = np.random.default_rng(603)
        delta = contributions(rng.normal(size=(40,2)),17,[123,540,2**40-1])
        self.assertEqual(delta.shape,(3,40))
