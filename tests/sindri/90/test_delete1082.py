import unittest
from delete1082 import omit,np


class LeaveOneOut(unittest.TestCase):
    def test_remove_before_clipping(self):
        a = np.array([[100,100,100,-100],[-100,-100,-100,100]],dtype=np.int8)
        old = a.copy()
        for j in range(4):
            v = omit(a,j)
            self.assertFalse(v[:,j].any())
            np.testing.assert_array_equal(np.clip(v.sum(1),-127,127),
                                          [127,-127] if j==3 else [100,-100])
        np.testing.assert_array_equal(a,old)
