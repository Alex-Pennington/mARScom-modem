# SPDX-License-Identifier: GPL-3.0-or-later
"""Run beside extracted worker.py and inputs/. Diagnostic only."""
from collections import Counter
from pathlib import Path
import json
import worker

def rotate(v):
    return v[-6:]+v[:-6]

def diff(a,b):
    return [i for i,(x,y) in enumerate(zip(a,b)) if x!=y]

def audit():
    counts=Counter()
    cases=[]
    for path in sorted(Path('inputs').glob('*.json')):
        if path.stem=='smoke': continue
        row=json.loads(path.read_bytes())
        if row['snr']!=-3: continue
        score=worker.score(row)
        arm=row['arms'][1]
        end=score['f2']['end']
        if end<0: continue
        truth=''.join(format(b,'08b') for b in bytes.fromhex(row['truth']))
        first=''.join(rotate(v) for _,v,_ in arm['blocks'])
        final=''.join(rotate(v) for _,_,v in arm['blocks'])
        a=set(diff(first,truth))
        b=set(diff(final,truth))
        key=score['guard'] if score['guard']!='veto' else 'veto-'+score['f2']['status']
        counts[key,'first payload errors' if a else 'first payload clean']+=1
        counts[key,'factor4 '+score['f4']['status']]+=1
        counts[key,'aligned' if end==len(truth) else 'shifted']+=1
        if score['f2']['status']=='wrong':
            size=len(arm['blocks'][0][1])
            cases.append([path.stem,key,end-len(truth),len(a),len(b),len(a&b),len(b-a),sorted({i//size for i in b}),score['f2']['unstable'],score['f4']['status']])
    if len(cases)!=12 or sum(counts[k,'aligned']+counts[k,'shifted'] for k in ('exact','wrong','veto-exact','veto-wrong'))!=283:
        raise ValueError('unexpected panel')
    for record in cases: print(record)
    for k,v in sorted(counts.items()): print(*k,v)
if __name__=='__main__': audit()
