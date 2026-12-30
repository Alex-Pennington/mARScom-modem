import unittest
from flag603ax import flags


class Disagreement(unittest.TestCase):
    def test_all_patterns(self):
        for ref in range(4):
            for a in range(4):
                for b in range(4):
                    row = (1,ref,a,b,3)
                    result = flags([(1,2,2,2,3),row])
                    self.assertEqual(bool(result),len({a,b,ref})>1)
                    if result:
                        counts = tuple(sum((x>>j&1)!=(y>>j&1) for j in range(2))
                                       for x,y in [(a,ref),(b,ref),(a,b)])
                        self.assertEqual(result,{1:counts})

    def test_empty(self):
        self.assertEqual(flags([]),{})
