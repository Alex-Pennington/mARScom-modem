"""Synthetic pair checks. No receiver or waveform work."""
import unittest

from cross1028 import gate


class GateTest(unittest.TestCase):
    def setUp(self):
        self.fields = ('150S','1','1','0.505','16.505','240')
        self.exact = self.fields,bytes(240),'E',0
        self.wrong = self.fields,bytes([1])*240,'W',240
        self.empty = (),b'','M',-1

    def test_null(self):
        self.assertEqual(gate('null',self.empty,self.empty),'empty')
        for a,b in ((self.empty,self.exact),(self.wrong,self.empty),(self.exact,self.exact)):
            self.assertEqual(gate('null',a,b),'stop')

    def test_controls(self):
        for kind in ('intact','pure'):
            self.assertEqual(gate(kind,self.exact,self.exact),'retain')
            self.assertEqual(gate(kind,self.wrong,self.exact),'stop')
            self.assertEqual(gate(kind,self.exact,self.wrong),'stop')

    def test_noise(self):
        self.assertEqual(gate('noise',self.wrong,self.exact),'repair')
        self.assertEqual(gate('noise',self.wrong,self.wrong),'unchanged wrong')
        self.assertEqual(gate('noise',self.exact,self.wrong),'stop')
        self.assertEqual(gate('noise',self.wrong,(self.fields,bytes([2])*240,'W',240)),'stop')

    def test_metadata(self):
        self.assertEqual(gate('noise',self.empty,self.empty),'stop')
        for i,value in enumerate(('300S','0','0','0.506','15.805','239')):
            fields = self.fields[:i]+(value,)+self.fields[i+1:]
            self.assertEqual(gate('noise',self.exact,(fields,*self.exact[1:])),'stop')


if __name__=='__main__':
    unittest.main()
