# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from earlier604hj import choices,summarize


class TestEarlier(TestCase):
    def test_ties_and_missing(self):
        self.assertEqual(choices('1',{'1':1,'3':4,'2':4}),('1','2'))
        self.assertEqual(choices('1',{'1':6}),('1',None))
        self.assertEqual(choices('1',{'4':3}),(None,'4'))

    def test_boundary(self):
        data=[([11,12,17],None),(None,[12,13,0]),([14,15,11],[1,12,0])]
        self.assertEqual(summarize(data),([11,12,11],[12,13,0],-2,[4,3]))
        with self.assertRaises(ValueError):
            summarize([(None,[13,5,0])])
