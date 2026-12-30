# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from extent604gm import classify,excluded,h,np,signs,solve,combinations


class Positions(TestCase):
    def test_shortcut_matches_direct(self):
        target='bdc132a070'
        alternate='ea03112bcb'
        rng=np.random.default_rng(604)
        labels=h.labels(target)
        soft=signs(h.labels(alternate))+0.25*rng.normal(size=(40,2))
        certs={}
        for k in (1,2):
            choices=list(combinations(range(7),k))
            kept,calls=classify(target,soft,choices,certs)
            self.assertEqual(kept,{q for q in choices if solve(soft,labels,q)[0]==target})
            self.assertLess(calls,len(choices))

    def test_strict_check(self):
        w='0123456789'
        with self.assertRaises(ValueError):
            excluded(w,w,np.zeros((40,2)))

    def test_exact_requires_separation(self):
        w='0000000000'
        with self.assertRaises(ValueError):
            classify(w,np.zeros((40,2)),[(2,)],{})
