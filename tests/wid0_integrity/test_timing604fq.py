# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from timing604fq import index_grid


class Grid(TestCase):
    def setUp(self):
        self.masks=[128]*40
        self.samples=[]
        for i in range(40):
            start=(360+i)*32
            for j in range(-7,39):
                n=start+j
                self.samples.append((n,n*4,1,.25,n*4+1.25))

    def test_overlapping_window_uses_own_timing(self):
        grid=index_grid(self.samples,self.masks,1,0)
        self.assertEqual(grid[0,31],grid[1,-1])
        self.assertEqual(grid[39,38][-1],(399*32+38)*4+1.25)

    def test_missing_phase_and_duplicate_read(self):
        for bad in [self.samples[1],(*self.samples[0][:-1],self.samples[0][-1]-.25)]:
            with self.assertRaises(AssertionError):
                index_grid([bad]+self.samples[1:],self.masks,1,0)
        with self.assertRaises(AssertionError):
            index_grid(self.samples,self.masks,1.000020,0)
