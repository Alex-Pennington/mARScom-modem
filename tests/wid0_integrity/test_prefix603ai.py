# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic in-memory checks only. No stream, socket or receiver invocation."""
from base64 import b64decode
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest import TestCase
from fragment603ah import compare

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
from live_110d import burst,journal


class Prefix(TestCase):
    def test_common(self):
        delta = compare('1122','1100','1001aa')
        self.assertEqual(delta,dict(common=2,old=2,new=4,fixed=0,added=2,extra_a=0,extra_b=1))
        self.assertEqual(compare('00','00bb','00ff')['added'],0)
        self.assertEqual(compare('00','ff','')['common'],0)

    def test_metadata(self):
        stream = SimpleNamespace(utc=lambda n:n)
        for size in (21,25,35):
            buf = bytes(range(size))
            for eom in ('0','1'):
                fields = dict(dcd='1',text=''.join('\\x%02x'%x for x in buf),bytes=str(size),
                              message='1',wid='0',interleaver='short',rate='75',bf='40',
                              stream_start_s='0',stream_end_s='1',eom=eom)
                msg = burst(fields,stream,0)
                self.assertEqual(b64decode(msg['data_b64']),buf)
                self.assertEqual(msg['complete'],eom=='1')
                self.assertEqual(journal(fields,0)['complete'],msg['complete'])
                self.assertEqual(msg['modem_verdict'],'accepted' if eom=='1' else 'no-eom')
                self.assertIsNone(burst(dict(fields,dcd='0'),stream,0))
