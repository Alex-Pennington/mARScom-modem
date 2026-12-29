# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic receipts only. No modem runs or remote operations."""
from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import cells876 as c
import test_bridge726 as fake


class Cells(unittest.TestCase):
    def test_pilot_partition(self):
        self.assertEqual(c.plan('aarch64').total(), 11184)
        self.assertEqual(c.plan('x86_64').total(), 11168)
        self.assertEqual(sum(n == 63 for n in c.plan('x86_64').values()), 16)

    def test_unaligned(self):
        self.assertEqual(c.damage('abcd',[1,0,1,16,'abcd'])['kind'],'unidentified')
        self.assertEqual(c.damage('abcd',[1,1,1,8,'ab'])['kind'],'wrong endpoint')
        with self.assertRaises(ValueError):
            c.damage('abcd',[1,1,1,16,'ab'])

    def test_reconcile(self):
        with TemporaryDirectory() as tmp:
            roots = [Path(tmp)/arch for arch in c.LANES.values()]
            # Modify exactly one invented strong reception. Preserve the existing
            # pilot-only gain, which must not enter the public cross-tabulation.
            base = fake.row
            def inject(t,x86):
                r = base(t,x86)
                if t[0] == 4810368:
                    _,ref,(a,p) = r
                    a[5:7], p[5:8] = [1,1], [1,1,1]
                    a[-1], p[-1] = fake.flip(ref,1), fake.flip(ref,6)
                return r
            with patch.object(fake,'row',inject):
                pins = {r.name:fake.fake_export(r) for r in roots}
            cells = {}
            for arch in c.LANES.values():
                cells[arch] = {k:Counter({'MMM' if k[0]=='null' else 'EEE':n})
                               for k,n in c.plan(arch).items()}
                for rows in c.frozen.roster(arch).values():
                    for t in rows:
                        if t[0] in (4800016,4900016,4800017,4810368):
                            code = {4800017:'EWW',4810368:'WWW'}.get(t[0],'WEE')
                            cells[arch][c.key(t)].update({'EEE':-1,code:1})
            with self.assertRaisesRegex(ValueError, 'digest'):
                c.audit(cells,*roots)
            with patch.dict(c.PINS,pins):
                report = c.audit(cells,*roots)
                self.assertFalse(report['frozen_screen'])
                self.assertEqual(report['x86']['strong_wrong'],[])
                case, = report['arm']['strong_wrong']
                self.assertFalse(case['stock_L_same_bytes'])
                self.assertEqual(case['stock']['bit_errors'],1)
                self.assertEqual(case['endpoint']['bit_errors'],2)
                self.assertNotIn(c.fixture(4810368),json.dumps(report))
                a = cells['aarch64']
                k, = [k for k,v in a.items() if v['WWW']]
                a[k].update({'EEE':1,'WWW':-1})
                with self.assertRaisesRegex(ValueError,'transitions'):
                    c.compare(roots[0],'aarch64',a)
                file = roots[0]/'batch-0648'/'result.json'
                obj = json.loads(file.read_text())
                obj[-1].pop()
                file.write_text(json.dumps(obj))
                with self.assertRaisesRegex(ValueError,'task rows'):
                    c.compare(roots[0],'aarch64',a)
