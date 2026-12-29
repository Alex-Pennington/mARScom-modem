"""Unmarked 300S phase reversal and dip at +/- one caller chunk."""
import json
from pathlib import Path
from random import Random
import sys

from unmarked850 import SHIFT, bits, changes, capture, inspect, load_core, require

SEEDS = ((8560101,900),(8560102,9000))
OFFSETS = (-480,480)


def collect(root,caller):
    for seed,sigma in SEEDS:
        for delta in OFFSETS:
            for r in capture(root,caller,seed,sigma,('step','dip'),SHIFT+delta):
                print(json.dumps(r),flush=True)


def check(root,path):
    core = load_core(root)
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    require(len({r['pcm'] for r in rows})==8,'PCM')
    keys = [(s,q,SHIFT+d,k) for s,q in SEEDS for d in OFFSETS for k in ('step','dip')]
    for r,key in zip(rows,keys,strict=True):
        require((r['seed'],r['sigma'],r['shift'],r['label'])==key,'identity')
        truth = bits(Random(r['seed']).randbytes(269))
        stream = bits(bytes.fromhex(r['paths']['stream']))
        bad = changes(stream[:2152],truth)
        passed = sorted(j for j in bad if r['records'][((j//8+1)*8-1)//180][6]=='1')
        print(key,'first',min(bad,default=None),'wrong and passing',passed,
              'q9 q10',[float(b[-2]) for b in r['records'][9:11]],flush=True)
        inspect(core,r)


if __name__=='__main__':
    root = Path(sys.argv[1]).resolve()
    if sys.argv[2]=='capture':
        collect(root,Path(sys.argv[3]).resolve())
    else:
        check(root,Path(sys.argv[2]))
