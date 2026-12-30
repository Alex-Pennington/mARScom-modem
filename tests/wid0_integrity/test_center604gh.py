# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from center604gh import np,masks


class Removal(TestCase):
    def test_partition(self):
        used=np.zeros((40,15))
        used[:,7]=1
        used[8,9]=1
        used[[11,12],14]=1
        saved=used.copy()
        arms=dict(masks(4801966,used))
        self.assertEqual([int(x.sum()) for x in arms.values()],[43,40,42,41])
        np.testing.assert_array_equal(arms['omit+2']+arms['omit+7'],used+arms['center'])
        np.testing.assert_array_equal(used,saved)

    def test_preserve_center(self):
        used=np.ones((40,15))
        c=dict(masks(1,used))['center']
        self.assertEqual(int(c.sum()),40)
        self.assertTrue(c[:,7].all())
        used[0,7]=0
        with self.assertRaises(AssertionError):
            list(masks(1,used))
