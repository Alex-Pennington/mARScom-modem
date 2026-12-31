# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import ceiling604ki as c


class Ceiling(TestCase):
    def test_recount_requires_both_witnesses(self):
        paths = tuple(range(10))
        known = [paths[:9], paths[1:]]
        self.assertEqual(c.cross_check(paths, [(0, 9)], known, 9, None), known)
        for cuts in ([], [(0, 1)], [(8, 9)]):
            with self.assertRaises(ValueError):
                c.cross_check(paths, cuts, known, 9, None)

    def test_unresolved_or_new_witness(self):
        for high, witness in [(10, None), (9, ([1], [1]))]:
            with self.assertRaises(ValueError):
                c.cross_check((), [], [], high, witness)
        with self.assertRaisesRegex(ValueError, 'unresolved'):
            c.classify(None, None, [], lambda ids: ('open', None))
