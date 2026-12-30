import unittest
from lag1076 import change,common


class Coverage(unittest.TestCase):
    def test_change(self):
        old = bytes(240)
        new = bytes([255])*240
        t = {'01':((0,1),old)}
        changed = change(t,new)
        self.assertEqual(int.from_bytes(changed['01'][1],'little'),1<<637)
        self.assertEqual(change(changed,old),t)
        self.assertEqual(t['01'][1],old)

    def test_missing_held_column(self):
        t = {str(i):((i,3),'rival') for i in range(3)}
        self.assertFalse(common(t))
        t['01'] = ((0,1),'rival')
        self.assertEqual(common(t),{'rival'})
