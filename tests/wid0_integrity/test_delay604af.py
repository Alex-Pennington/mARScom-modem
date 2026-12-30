import unittest
from delay604af import peaks,detail


class PeakLocations(unittest.TestCase):
    def test_boundary_and_floor(self):
        v = [0.]*65
        v[32],v[25],v[40] = 1.,.6,.45
        self.assertEqual(peaks(v,4),[(.6,-7),(.45,8)])
        profile = 'Profile 0 0 4 '+' '.join(x.hex() for x in v)
        frames = 'Frames 0 2 9'
        self.assertEqual(detail([frames,profile],0)[-2:],(0,0))
        self.assertEqual(detail([frames,profile,profile,'Called 0 0'],0)[-2:],(1,0))

    def test_strict_local_maxima(self):
        v = [0.]*65
        v[32],v[23],v[24],v[0] = 1.,.9,.9,1.1
        self.assertEqual(peaks(v,4),[(0,0),(0,0)])
