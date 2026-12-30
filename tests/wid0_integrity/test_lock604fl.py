# SPDX-License-Identifier: GPL-3.0-or-later
import math
from unittest import TestCase
from lock604fl import PRE, GATE, expected


class Fit(TestCase):
    def test_trace_line_boundaries(self):
        for trace in (PRE,GATE):
            self.assertIn(r'\n"',trace)
            self.assertNotIn(r'\\n"',trace)

    def test_gain_frequency_reference(self):
        a=(0,0,0,1.,2400.,0.,1.,0.,0,0)
        b=(0,0,1.,1.000020,4800.,.25,0.,2.,0,0)
        self.assertEqual(expected(a,b,0), (1.,0,2400.,0.,1.,0.))
        self.assertEqual(expected(a,b,15),(1.000020,1.,4800.,.25,0.,2.))
        shift=expected(a,b,2)
        self.assertAlmostEqual(shift[4],0.)
        self.assertAlmostEqual(shift[5],-1.)
        self.assertEqual(expected(a,b,4),(1.,0,4800.,.25,1.,0.))
        self.assertAlmostEqual(math.hypot(*expected(a,b,8)[4:]),2.)
