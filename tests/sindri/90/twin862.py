"""One encoder input distinguishes marked 239 from intentionally unmarked 269."""
import json
from pathlib import Path
from random import Random
import sys

from near861 import MARK
from unmarked850 import bits, changes, load_core, capture, require, decode

CASES = ((8620101,0),(8620102,31))


def pair(seed,bit):
    short = Random(seed).randbytes(239)
    long = bytearray(short+MARK+bytes(26))
    long[239+bit//8] ^= 1<<(bit%8)
    # The marked encoder appends EOM, 144 zero flush bits, then pads to
    # 12 blocks. The unmarked encoder appends six zeros, then block padding.
    a = bits(short+MARK)+[0]*(144+72)
    b = bits(long)+[0]*(6+2)
    require(len(a)==2160 and changes(a,b)=={1912+bit},'twin')
    return short,bytes(long)


def collect(root,caller):
    for seed,bit in CASES:
        for payload in pair(seed,bit):
            marked = len(payload)==239
            for r in capture(root,caller,seed,9000,('full','step'),180960,payload=payload,marked=marked):
                print(json.dumps(dict(r,marked=marked)),flush=True)


def assess(core,r,data):
    soft,p,h = r['soft'],r['p'],r['h']
    truth = bits(data)
    target = 1912 if r['marked'] else -1
    u = [x for s in soft for x in core.combine(list(zip(p,s,strict=True)))]
    raw = core.decode(u,True)
    require(raw[:2126]==decode(u),'independent')
    native = core.marker(raw)
    stream = bits(bytes.fromhex(r['paths']['stream']))
    require(stream==raw[:(native//8)*8 if native>=0 else len(raw)],'stream')
    flags = []
    for rec in r['records']:
        span,low,q,floor = map(float,rec[11:])
        flags.append(int(span>=low and q>=floor))
        require(flags[-1]==int(rec[6]),'quality')
    require(all(flags)==int(h['stream_ok']),'native verdict')
    result = []
    for arm in ('stream','whole'):
        out = bytes.fromhex(r['paths'][arm])
        result.append((int(h[arm+'_ok']),len(out),int(h['seq_'+arm[0]]),
                       sum(x!=y for x,y in zip(bits(out),truth))))
    online,actions,end = core.replay(soft,p)
    edited = u
    if actions:
        (j,a,b,_,_,prior), = actions
        require(j==9 and not prior and raw[:1616]==online[:1616],'edits')
        edited = u[:3240]+core.combine(core.window(soft[j],soft[j+1],p),a,b)+u[3960:]
    full = core.decode(edited,True)
    require(full[:len(online)]==online and decode(edited[:3960])==full[:1946],'prefix')
    errors = changes(full[:len(truth)],truth)
    new = errors-changes(raw[:len(truth)],truth)
    print(r['seed'],len(data),r['label'],result,'end native/replay/expected',
          native,end,target,'replay errors/new',len(errors),len(new),'actions',actions,flush=True)
    if r['label']=='full':
        require(result==[(1,239,1,0) if r['marked'] else (1,270,0,0)]*2 and not actions,'controls')
    return (native==target, end==target==core.marker(full), not errors,
            all(not ok or (n==len(data)+(not r['marked']) and seq==int(r['marked']) and not wrong)
                for ok,n,seq,wrong in result))


def audit(root,path):
    core = load_core(root)
    rows = [json.loads(l) for l in path.read_text().splitlines()]
    require(len({r['pcm'] for r in rows})==8,'distinct')
    keys = [(s,d,k) for s,i in CASES for d in pair(s,i) for k in ('full','step')]
    results = []
    for r,(s,d,k) in zip(rows,keys,strict=True):
        require((r['seed'],r['marked'],r['label'],r['shift'],r['sigma'])==
                (s,len(d)==239,k,180960,9000),'identity')
        results.append(assess(core,r,d))
    print('passes',list(map(sum,zip(*results))),'overall',all(map(all,results)))


if __name__=='__main__':
    root = Path(sys.argv[1]).resolve()
    if sys.argv[2]=='capture':
        collect(root,Path(sys.argv[3]).resolve())
    else:
        audit(root,Path(sys.argv[2]))
