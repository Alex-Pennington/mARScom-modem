import unittest
from ending603ay import inspect_word


class Boundary(unittest.TestCase):
    def test_only_complete_words(self):
        for end in range(0,241,8):
            rows = [(0,0,1,1,1)]*((end+71)//40)
            self.assertEqual(set(inspect_word(rows,end)),set(range(end//40)))
            with self.assertRaises(AssertionError):
                inspect_word(rows[:-1],end)

    def test_missing(self):
        with self.assertRaises(AssertionError):
            inspect_word([],-1)
