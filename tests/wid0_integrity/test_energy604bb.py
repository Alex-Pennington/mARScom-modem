# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from energy604bb import np,digits,energy,masks,winner,raw


class Energy(TestCase):
    def test_clean_and_rotated(self):
        w = np.arange(40)%3==0
        w = w.astype(int)
        c = np.zeros((40,15,4),complex)
        c[np.arange(40),:,digits(w[None])[0]] = 2j
        used = np.zeros((40,15),bool)
        used[:,7] = used[2,1] = True
        for mask,k in zip(masks(used),(1,2,15)):
            q = energy(c,mask)
            np.testing.assert_array_equal(q,energy(1j*c,mask))
            np.testing.assert_array_equal(winner(q),w)
            self.assertEqual(raw(q,w),160*k)

    def test_tie_rejected(self):
        with self.assertRaises(AssertionError):
            winner(np.ones((40,4)))
