"""Check marked-as-passing unmarked payloads at both 300S caller revisions."""
import json
from pathlib import Path
from random import Random
import sys

from visibility851 import observe
from unmarked850 import bits, changes, capture, require, SHIFT

FRESH = (8570101,8570102)
ORIGINAL = 8560102


def collect(root,caller):
    for seed in (ORIGINAL,*FRESH):
        arms = ('full',) if seed==ORIGINAL else ('full','step','dip')
        for r in capture(root,caller,seed,9000,arms,SHIFT-480):
            print(json.dumps(r),flush=True)


def check(current,previous,prior,new):
    old = [json.loads(l) for l in prior.read_text().splitlines()]
    rows = [r for r in old if r['seed']==ORIGINAL]
    rows.extend(json.loads(l) for l in new.read_text().splitlines())
    require(len({r['pcm'] for r in rows})==11,'inputs')
    keys = [(ORIGINAL,k,d) for d in (-480,480) for k in ('step','dip')]
    keys += [(ORIGINAL,'full',-480)]
    keys += [(s,k,-480) for s in FRESH for k in ('full','step','dip')]
    prior_bytes = set()
    for r,key in zip(rows,keys,strict=True):
        seed,label,d = key
        require((r['seed'],r['label'],r['sigma'],r['shift'])==(seed,label,9000,SHIFT+d),'key')
        a = observe(current,r)
        b = observe(previous,r)
        require(a==b,'release drift')
        truth = Random(seed).randbytes(269)
        outputs = [bytes.fromhex(r['paths'][name]) for name in ('stream','whole')]
        errors = [changes(bits(truth),bits(out[:269])) for out in outputs]
        for name,out in zip(('stream','whole'),outputs,strict=True):
            require(len(out)==270 and r['h']['seq_'+name[0]]=='0','sequence')
            if label!='step':
                require(out==truth+b'\0' and r['h'][name+'_ok']=='1','control')
        if label=='step':
            first = min(errors[0],default=None)
            print('step',seed,d,'errors',*[len(e) for e in errors],
                  'shared',len(errors[0]&errors[1]),'ok',r['h']['stream_ok'],r['h']['whole_ok'],'same',outputs[0]==outputs[1],
                  'first',first,'record 10',a[10][1:3],r['records'][10][-2],flush=True)
            if seed==ORIGINAL:
                require(first==1808 and len(errors[0])==38 and outputs[0]==outputs[1]
                        and a[10][1:3]==('1','412800') and r['h']['stream_ok']=='1','replay')
                prior_bytes.add(outputs[0])
    require(len(prior_bytes)==1,'offsets')


if __name__=='__main__':
    if sys.argv[1]=='capture':
        collect(*(Path(x).resolve() for x in sys.argv[2:]))
    else:
        check(*(Path(x).resolve() for x in sys.argv[1:]))
