# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from paths604fi import parse
from clock604fi import extract, verify


def trace(arm,alt=0,gate=0):
    return (f'Q {arm} 0x1p+0\n'+'S 0x1p+0\n'*40+
            f'B 0x1.2p-2 {alt} 0\nD 0000000000 0000000001 0000000001\n'
            f'Gate {arm} 0 {gate} 0 {gate} 0x1p+0\n').encode()


class Gate(TestCase):
    def test_quality_window_is_insufficient(self):
        raw=trace(0)+trace(1,1,1)
        data,gates=extract(raw)
        self.assertEqual(data[0][1][0][1],.28125)
        self.assertEqual(gates[0],[(0,0,0,1.0)])
        self.assertEqual(gates[1],[(1,0,1,1.0)])
        with self.assertRaises(AssertionError):
            extract(trace(0,0,1)+trace(1))

    def test_bytes_checked_against_trace(self):
        def stream(arm):
            head,body=trace(arm).split(b'\n',1)
            return (head+b'\nTrial -1\n'+body.split(b'Gate ')[0]+
                    b'Bytes -1 0000000001\nResult 1 40 1\n')
        raw=stream(0)+stream(1)
        self.assertEqual(parse(raw)[2][-1],'0000000001')
        with self.assertRaises(AssertionError):
            parse(raw.replace(b'Bytes -1 0000000001',b'Bytes -1 0000000002',1))

    def test_reject_wrong_retained_prefix(self):
        ref='0'*106
        blocks=[None]*9+[[[],.239278,0,0,['000007ffff','000003ffff','000003ffff']]]
        arm=[1,1,0,-1,9,ref[:90]]
        verify(arm,ref,blocks,False)
        with self.assertRaises(AssertionError):
            verify(arm[:-1]+['1'+ref[:89]],ref,blocks,False)

    def test_complete_and_partial_words(self):
        from clock604fi import payload_errors
        self.assertEqual(payload_errors('0'*106, ['0'*90+'f'*5+'7'+'0'*10]), [0]*9+[23,0])
        self.assertEqual(payload_errors('0'*106, ['0'*90]), [0]*9)
        self.assertEqual(payload_errors('0'*106, ['0'*100+'f'*6]), [0]*10+[24])
