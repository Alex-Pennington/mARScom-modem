# SPDX-License-Identifier: GPL-3.0-or-later
"""Invented fixtures only. No scientific results or fleet receipts."""
from pool_gate import *
from tempfile import TemporaryDirectory
import unittest
class Tests(unittest.TestCase):
    def test_gate(self):
        with TemporaryDirectory() as d:
            roots=[Path(d)/a for a in ('aarch64','x86_64')]
            for root in roots:
                for (name,s),tasks in roster(root.name).items():
                    rows=[]
                    for t in tasks:
                        truth=w['SMOKE'] if name=='smoke' else 'ab'*12
                        a=[1,1,1,len(truth)*4,4,0,0,0,100,110,0,0,12,truth]
                        if t[8]=='null':a[1:4]=[0,0,-1];a[-1]=''
                        p=a.copy()
                        if name=='batch-0001':
                            a[-1]='cd'*12
                            a[5:7]=[1,1];p[5:8]=[1,1,1]
                        rows.append([t,truth,[a,p]])
                    (root/name).mkdir(parents=True)
                    (root/name/'result.json').write_text(json.dumps([name,root.name,rows]))
            result=gate(*roots)
            self.assertTrue(result['screen_pass'])
            self.assertEqual(result['report']['combined']['primary']['gains'],32)
            self.assertEqual(result['x86']['pilot']['n'],16)
            def edit(name,mode):
                f=roots[0]/name/'result.json'
                obj=json.loads(f.read_text())
                row=obj[2][0];a,p=row[2]
                if mode=='timing':p[8]+=5
                if mode=='bad':p[-1]='ce'*12;a[5:7]=[1,1];p[5:8]=[1,1,1]
                if mode=='null':
                    for v in (a,p):v[2:4]=[1,0]
                if mode=='bridge':
                    for v in (a,p):v[-1]='ee'*12
                if mode=='seed':row[0][0]+=1
                f.write_text(json.dumps(obj))
            edit('batch-0707','timing')
            self.assertTrue(gate(*roots)['checks']['bridge_match'])
            edit('batch-0707','bridge');edit('batch-0002','bad');edit('batch-0698','null')
            r=gate(*roots)
            for key in ['integrity','null_clean','bridge_match']:self.assertFalse(r['checks'][key])
            self.assertFalse(r['screen_pass'])
            edit('batch-0003','seed')
            with self.assertRaises(ValueError):gate(*roots)
            (roots[0]/'smoke'/'result.json').unlink()
            with self.assertRaisesRegex(ValueError,'roster'):gate(*roots)
if __name__=='__main__':unittest.main()
