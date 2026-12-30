# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from geometry604gi import interior,assess,np


class Geometry(TestCase):
    def test_inside_and_outside(self):
        row=np.array([0,1,-1+2j,-1-2j])
        for z in [row,3j*row+4-2j,np.conj(row)]:
            self.assertTrue(interior(z,0))
            for j in (1,2,3):
                self.assertFalse(interior(z,j))

    def test_boundary_unsupported(self):
        for row in ([0,-1,1,1j],[0,1,2,3],[0,0,0,0]):
            with self.assertRaises(ValueError):
                interior(np.array(row,dtype=complex),0)

    def test_label_pairing(self):
        z=np.tile(np.array([1,0,-1+2j,-1-2j]),(3,1))
        np.testing.assert_array_equal(assess(z,[1,0,1]),[True,False,True])
        with self.assertRaises(ValueError):
            assess(z,[1,2])
