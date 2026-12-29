"""Full-history readout of already selected 300S windows. No release changes."""
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory

import twins843
from cross853 import PIN
from unmarked850 import load_core, bits, changes, require
from pins857 import ORIGINAL, FRESH


def native(exe,u):
    data = ' '.join(map(str,[35,len(u)//2,*u]))+'\n'
    line = subprocess.check_output([exe],input=data,text=True).strip()
    require(len(line)==len(u)//2,'length')
    return list(map(int,line))


def check(core,exe,r,*,payload=None):
    truth = bits(Random(r['seed']).randbytes(269) if payload is None else payload)
    p,soft = r['p'],r['soft']
    u = [x for s in soft for x in core.combine(list(zip(p,s,strict=True)))]
    raw = native(exe,u)
    require(raw==bits(bytes.fromhex(r['paths']['stream']))==core.decode(u,True),'stock')
    online,actions,end = core.replay(soft,p)
    edited = u
    if actions:
        (i,lo,hi,_,_,prior), = actions
        require(i==9 and not prior and online[:1616]==raw[:1616],'prior')
        edited = u[:3240]+core.combine(core.window(soft[i],soft[i+1],p),lo,hi)+u[3960:]
    replay = native(exe,edited)
    require(online==replay[:2126] and replay==core.decode(edited,True),'full')
    require(core.decode(edited[:3960])==replay[:1946],'feed 11')
    bad,after = [changes(v[:2152],truth) for v in (raw,replay)]
    print(r['seed'],r['label'],r['shift']//48,r['h']['stream_ok'],
          'errors by horizon',[(sum(j<n for j in bad),sum(j<n for j in after))
                                for n in (1946,2126,2152)],
          'new',len(after-bad),'actions',actions,flush=True)
    require(end==core.marker(raw)==core.marker(replay)==-1,'invented end')
    require(not after and replay[2152:]==[0]*8,'payload and padding')
    if r['label']!='step':
        require(not actions and raw==replay,'controls')


if __name__=='__main__':
    core = load_core(Path(sys.argv[1]).resolve())
    twins843.PIN = PIN
    rows = [json.loads(l) for l in Path(sys.argv[2]).read_text().splitlines()]
    keys = [(ORIGINAL,'full')]+[(s,k) for s in FRESH for k in ('full','step','dip')]
    require(len({r['pcm'] for r in rows})==7,'coverage')
    with TemporaryDirectory() as tmp:
        exe = twins843.build(Path(tmp))
        for key,r in zip(keys,rows,strict=True):
            require(key==(r['seed'],r['label']) and r['sigma']==9000 and r['shift']==180960,'arm')
            check(core,exe,r)
