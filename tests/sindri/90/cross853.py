"""Hold 300S payload and Gaussian draws fixed while crossing the two noise levels."""
import json
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory

import twins843
from margin845 import compare
from unmarked850 import SEEDS, SHIFT, capture, load_core, bits, changes, require, decode

TARGET = 1799
PIN = '7277795f3b98a300d80f2be224141048cc38aed0'


def collect(root,caller):
    for seed,sigma in SEEDS:
        for r in capture(root,caller,seed,9900-sigma,('step','dip')):
            print(json.dumps(r),flush=True)


def cases(prior,new):
    seen = set()
    for path,swap in ((prior,False),(new,True)):
        roster = [(s,9900-q if swap else q,k) for s,q in SEEDS for k in ('step','dip')]
        rows = [json.loads(l) for l in path.read_text().splitlines()]
        for r,key in zip((r for r in rows if r['label']!='full'),roster,strict=True):
            require((r['seed'],r['sigma'],r['label'])==key and r['shift']==SHIFT,'identity')
            require(r['pcm'] not in seen,'duplicate')
            seen.add(r['pcm'])
            yield r


def check(root,prior,new):
    core = load_core(root)
    with TemporaryDirectory() as tmp:
        twins843.PIN = PIN
        exe = twins843.build(Path(tmp))
        for r in cases(prior,new):
            truth = bits(Random(r['seed']).randbytes(269))
            out = bits(bytes.fromhex(r['paths']['stream']))
            u = [v for s in r['soft'] for v in core.combine(list(zip(r['p'],s,strict=True)))]
            require(len(u)==4320 and decode(u)==out[:2126] and core.decode(u,True)==out,'identity')
            bad = changes(out[:2152],truth)
            costs,sets = compare(exe,u,truth,bad,TARGET)
            passed = []
            for rec in r['records']:
                span,low,q,floor = map(float,rec[11:])
                require(int(rec[6])==(span>=low and q>=floor),'flag')
                passed.append(int(rec[6]))
            require(len(passed)==12 and all(passed)==int(r['h']['stream_ok']),'final')
            if r['label']=='dip':
                require(not bad and all(passed) and r['h']['seq_s']=='0','control')
            print(r['seed'],r['sigma'],r['label'],'errors',len(bad),'first',min(bad,default=None),
                  'record9,10',passed[9:11],'accepted',int(all(passed)),'gaps',costs,
                  'target',[int(TARGET in s) for s in sets],'prior',len([j for j in bad if j<1616]))


if __name__=='__main__':
    root = Path(sys.argv[1]).resolve()
    if sys.argv[2]=='capture':
        collect(root,Path(sys.argv[3]).resolve())
    else:
        check(root,Path(sys.argv[2]),Path(sys.argv[3]))
