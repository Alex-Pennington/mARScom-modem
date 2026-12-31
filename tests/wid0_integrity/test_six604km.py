# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import six604km as km


class Coverage(unittest.TestCase):
    a, b, c = (tuple(range(i, i + 6)) for i in range(3))
    upper = tuple(range(7))

    def test_prior_identity(self):
        self.assertEqual(km.membership([self.a, self.b]), km.membership([self.b, self.a]))
        self.assertNotEqual(km.membership([self.a, self.b]), km.membership([self.c, self.a]))

    def test_equal_counts_different_membership(self):
        with self.assertRaisesRegex(ValueError, 'membership'):
            km.check_survivors([self.a, self.b], [self.b], [self.a])

    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError, 'membership'):
            km.check_survivors([self.a], [self.a, self.a], [self.a])

    def test_preserve_larger_sets(self):
        before = [self.a, self.b, self.c, self.upper]
        accepted = [self.a, self.b]
        km.check_survivors(before, accepted + [self.a[:-1], self.upper], accepted)
        with self.assertRaisesRegex(ValueError, 'membership'):
            km.check_survivors(before, accepted, accepted)

    def test_incomplete_inheritance(self):
        with self.assertRaisesRegex(ValueError, 'initial sets'):
            km.classify(None, None, [(i,) for i in km.h.k.PATHS], [], None, None)
