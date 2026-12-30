# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from unittest.mock import patch
from subtract604gr import Counter,subtract,intersection,shared,np,h


class Subtraction(TestCase):
    def test_identity_at_any_index(self):
        a=shared(np.array([list('xxzy'),list('xxzy')]))
        b=shared(np.array([list('yyxx'),list('yybx')]))
        self.assertEqual(subtract(a,b),{'z':1})
        self.assertEqual(a,{'x':2,'y':1,'z':1})
        self.assertEqual(subtract(a,{}),a)
        self.assertFalse(subtract(a,a))

    def test_two_frontiers(self):
        def score(w,z,m):
            return np.array([z[w]])
        frames=[{'a':2,'b':3,'c':0},{'a':2,'b':1,'c':4}]
        with patch.object(h,'score',score):
            self.assertEqual(intersection({'a':4,'b':2,'c':1},frames,None),{'a'})
            self.assertEqual(intersection({'b':1,'c':1},frames,None),set())
            self.assertEqual(intersection({},frames,None),set())
