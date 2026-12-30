# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from merge604gx import counts,np


class AgreementUnion(TestCase):
    def test_support_is_per_index_and_word(self):
        a=np.array([list("aabb"),list("aabd")])
        b=np.array([list("abbb"),list("abbb")])
        self.assertEqual(counts([a]),{'a':2,'b':1})
        self.assertEqual(counts([a,b]),{'a':2,'b':3})
        self.assertEqual(counts([b,a,b]),counts([a,b]))

    def test_no_cross_pairing(self):
        a=np.array([list("xy"),list("yx")])
        self.assertFalse(counts([a,a[::-1]]))
        with self.assertRaises(ValueError):
            counts([a,a[:,:1]])
