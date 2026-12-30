# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from force604gk import solve,signs,bonus,h,np


class Force(TestCase):
    def test_force_beats_large_observations_and_keeps_input(self):
        labels=h.labels('abcd01234f')
        soft=-1e4*signs(labels).astype(float)
        before=soft.copy()
        w,_=solve(soft,labels,(17,33))
        np.testing.assert_array_equal(h.labels(w)[[17,33]],labels[[17,33]])
        np.testing.assert_array_equal(soft,before)

    def test_all_fixed(self):
        t='0123456789'
        labels=h.labels(t)
        soft=np.random.default_rng(604).normal(size=(40,2))
        self.assertEqual(solve(soft,labels,range(40)),(t,0.))

    def test_positive_input_needs_no_bonus(self):
        labels=h.labels('0123456789')
        self.assertEqual(bonus(signs(labels),labels,(5,)),0.)
        with self.assertRaises(ValueError):
            bonus(signs(labels),labels,(5,5))

    def test_invalid_observation(self):
        with self.assertRaises(ValueError):
            solve(np.full((40,2),np.nan),h.labels('0123456789'),(1,))

    def test_positive_threshold_and_tied_class(self):
        t='0123456789'
        labels=h.labels(t)
        soft=signs(labels).astype(float)
        soft[17,0]*=-100
        threshold=bonus(soft,labels,(17,))
        self.assertGreater(threshold,0)
        for delta in (-1e-5,1e-5):
            z=soft.copy()
            z[17]+=(threshold+delta)*signs(labels[17])
            self.assertEqual(solve(z,labels,())[0]==t,delta>0)
        with self.assertRaises(ValueError):
            bonus(np.zeros((40,2)),labels,(17,))
