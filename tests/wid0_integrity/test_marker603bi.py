import unittest
from marker603bi import warning


class MarkerConsistency(unittest.TestCase):
    def test_joint_not_crossed(self):
        self.assertFalse(warning([(17,3),(18,3)]))
        self.assertFalse(warning([(0,0),(15,8)]))
        self.assertFalse(warning([(0,2),(0,0)]))
        self.assertTrue(warning([(14,0),(17,6)]))
        self.assertTrue(warning([(0,0),(5,0)]))
