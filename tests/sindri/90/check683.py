"""Local metrics and cheapest rejoining convolutional path at native release."""
import json
from pathlib import Path
import sys
from reliability683 import OLD, SPARSE, FRESH, configure, require


def branches(state,bit):
    v = state | (bit<<6)
    return v>>1, (v & 0x5b).bit_count()%2, (v & 0x79).bit_count()%2


def rival(u):
    # Relative to the emitted sequence. Start and rejoin with identical
    # encoder state. Permit only one excursion, starting in the scored block.
    paths = {}
    best = None
    for i in range(len(u)//2):
        if i<90:
            paths[0] = (0,i)
        following = {}
        for s,(cost,start) in paths.items():
            for bit in (0,1):
                if not s and not bit:
                    continue
                dst,a,b = branches(s,bit)
                pair = (cost + a*u[2*i]+b*u[2*i+1],start)
                if dst==0:
                    item = pair+(i,)
                    if best is None or item<best:
                        best = item
                elif dst not in following or pair<following[dst]:
                    following[dst] = pair
        paths = following
    return best


def features(u):
    require(len(u)==292 and all(type(x)==int and -128<=x<=128 for x in u),'signed')
    x = u[:180]
    windows = [x[i:i+14] for i in range(0,168,2)]
    return (sum(v<0 for v in x),max(sum(v<0 for v in w) for w in windows),
            sum(-v for v in x if v<0),min(sum(map(abs,w)) for w in windows),
            min(sum(w) for w in windows),*rival(u))


def read(p):
    return list(map(json.loads,Path(p).read_text().splitlines()))


def check(p,*retained):
    old = {x['pcm']:x for path in retained for x in read(path)}
    rows = read(p)
    require(len({r['pcm'] for r in rows})==17,'inventory')
    roster = [(t,s,k) for t,s in OLD+SPARSE+FRESH for k in configure(t,s)[0]]
    for r,(task,seed,label) in zip(rows,roster,strict=True):
        require((r['seed'],r['task'],r['label'])==(seed,task,label),'order')
        b = r['blocks'][7]
        f = features(b['signed'])
        require(f[0]==b['mismatches'] and b['before_finish'] and
                b['passed']==(b['span']>=0 and b['margin']>=0),'gate')
        if retained and (task,seed) in OLD+SPARSE:
            prev = old[r['pcm']]
            require(all(prev[k]==r[k] for k in ('seed','label','whole','stream')),'verdict')
            for x,y in zip(prev['blocks'],r['blocks'],strict=True):
                require(all(x[k]==v for k,v in y.items() if k!='signed'),'block drift')
        print(seed,task.split('-')[-1],int(b['passed']),len(b['bits']),
              round(b['margin']+.5,4),*f,r['whole']['overlap_bit_errors'],r['stream']['overlap_bit_errors'])


if __name__=='__main__':
    check(*sys.argv[1:])
