"""Valid 269-byte payloads one bit from a sequence marker at byte 239."""
import json
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory

import twins843
from tail859 import check, PIN
from unmarked850 import load_core, capture, changes, bits, require

CASES = ((8610101,0),(8610102,31))
MARK = bytes.fromhex('d2a6a54d')


def payload(seed,j):
    data = bytearray(Random(seed).randbytes(269))
    data[239:243] = MARK
    data[239+j//8] ^= 1<<(j%8)
    require(changes(bits(data[239:243]),bits(MARK))=={j},'distance')
    return bytes(data)


def collect(root,caller):
    for seed,j in CASES:
        for r in capture(root,caller,seed,9000,shift=180960,payload=payload(seed,j)):
            print(json.dumps(r),flush=True)


def audit(root,path):
    core = load_core(root)
    twins843.PIN = PIN
    rows = [json.loads(l) for l in path.read_text().splitlines()]
    require(len({r['pcm'] for r in rows})==6,'coverage')
    with TemporaryDirectory() as tmp:
        exe = twins843.build(Path(tmp))
        keys = [(s,j,k) for s,j in CASES for k in ('full','step','dip')]
        for r,(s,j,k) in zip(rows,keys,strict=True):
            data = payload(s,j)
            require((r['seed'],r['label'],r['sigma'],r['shift'])==(s,k,9000,180960),'arm')
            require(core.marker(bits(data))==-1,'embedded EOM')
            for name in ('stream','whole'):
                raw = bytes.fromhex(r['paths'][name])
                ok = int(r['h'][name+'_ok'])
                seq = int(r['h']['seq_'+name[0]])
                print(s,j,k,name,ok,seq,len(raw),'errors',
                      sum(x!=y for x,y in zip(bits(raw),bits(data))),
                      'distance',sum(x!=y for x,y in zip(bits(raw[239:243]),bits(MARK))),flush=True)
                require(not seq and len(raw)==270,'false ending')
                if k!='step':
                    require(ok and raw==data+b'\0','control')
            check(core,exe,r,payload=data)


if __name__=='__main__':
    root = Path(sys.argv[1]).resolve()
    if sys.argv[2]=='capture':
        collect(root,Path(sys.argv[3]).resolve())
    else:
        audit(root,Path(sys.argv[2]))
