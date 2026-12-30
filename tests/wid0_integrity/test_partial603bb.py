from unittest import TestCase
from partial603bb import classify


class Region(TestCase):
    def test_positions(self):
        for size in range(5,21):
            for i in range(size):
                truth = '00'*size
                payload = '00'*i+'80'+'00'*(size-1-i)
                arm = [1,1,1,8*size,payload]
                row = ([0]*8+['dual'],truth,[arm,arm])
                early = i<(size//5)*5
                self.assertEqual(classify(row),None if size%5==1 else (early,not early))

    def test_exclusions(self):
        a = [1,1,1,16,'8000']
        for p in ([1,1,1,16,'0100'],[1,0,1,16,'8000'],
                  [1,1,0,-1,'8000'],[1,1,1,24,'8000']):
            self.assertIsNone(classify(([0]*8+['dual'],'0000',[a,p])))
