# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from dynamic604cg import case, grade, decision, np
from pooling604cf import explained


class TestDynamic(unittest.TestCase):
    def test_disjoint_row(self):
        self.assertEqual(case(31126431), [31126431, -3, -75, -20, 1, 6, 2350, 'dual', 1])
        self.assertEqual(case(31126435, -3, 'null')[7], 'null')

    def test_overlapping_sum(self):
        rng = np.random.default_rng(60423)
        x = rng.normal(size=(26, 16))
        x[:, :2] = 10.
        even = explained(x[::2]+x[1::2]).sum(0)
        odd = explained(x[1:-1:2]+x[2:-1:2]).sum(0)+explained(x[[0, -1]]).sum(0)
        both = explained(x[1:]+x[:-1]).sum(0)+explained(x[[0, -1]]).sum(0)
        np.testing.assert_allclose(even+odd, both, atol=1e-12, rtol=0)

    def test_eom(self):
        r = (1, 1, 1, 16, 1, 'aabb')
        self.assertEqual(grade('aabb', r, False), ('exact', 16, 0))
        self.assertEqual(grade('aabb', r, True)[0], 'false')
        self.assertEqual(grade('aabb', (1, 1, 1, 8, 1, 'aa'), False), ('wrong', 8, 0))
        self.assertEqual(grade('aabb', (1, 1, 0, -1, 1, 'ab'), False), ('missing', 8, 1))

    def test_limits(self):
        for a, b in [(('missing', 80, 0), ('missing', 40, 0)),
                     (('wrong', 80, 8), ('wrong', 80, 9)),
                     (('missing', 80, 8), ('wrong', 80, 8)),
                     (('exact', 80, 0), ('missing', 80, 0)),
                     (('none', 0, 0), ('false', 0, 0))]:
            self.assertEqual(decision(a, b), 'reject')
        self.assertEqual(decision(('wrong', 80, 8), ('exact', 80, 0)), 'gain')
        self.assertEqual(decision(('wrong', 80, 8), ('wrong', 80, 7)), 'other')
