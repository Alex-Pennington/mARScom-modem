"""Score each frame by other bits' cross-repeat agreement. No decoder changes."""
from collections import defaultdict
import sys

import check824
import check826
from check824 import read, require, rank, unpack


def sign(x):
    return int(x>0)-int(x<0)


def risks(raw,frames):
    # Receiver observables only, in native repeat order.
    require(len(raw)==len(frames)==720,'shape')
    by_frame = defaultdict(dict)
    for j,(x,f) in enumerate(zip(raw,frames,strict=True)):
        i = j//4
        rest = sum(raw[4*i:4*i+4])-x
        # Keep separate entries if more than one copy shares this frame.
        by_frame[f][j] = sign(x)*sign(rest)
    require(sorted(by_frame)==list(range(252,288)) and
            all(len(v)==20 for v in by_frame.values()),'frames')
    out = []
    for j,f in enumerate(frames):
        peers = [a for t,a in by_frame[f].items() if t//4!=j//4]
        require(len(peers) in (18,19),'same-frame siblings')
        out.append(-sum(peers)*(342//len(peers)))  # common scale for the mean
    return out


def run(first,second):
    seen = set()
    good = 0
    for path,keys in [(first,check824.CASES),(second,check826.CASES)]:
        for r,key in zip(read(path),keys,strict=True):
            require((r['task'],r['seed'])==key and r['pcm'] not in seen,'identity')
            seen.add(r['pcm'])
            b = r['blocks'][7]
            rows,q = unpack(b)
            frames = [f for i,x,f,t,z in rows]
            values = risks(b['raw822'],frames)
            require(values==risks([x for i,x,*_ in rows],frames),'orientation')
            # Changing this group must leave its own four scores invariant.
            for j in range(0,720,4):
                raw = b['raw822'].copy()
                raw[j:j+4] = [0]*4
                require(risks(raw,frames)[j:j+4]==values[j:j+4],'leakage')
            if key[0].endswith('pure'):
                require(all(r[m]['ok'] and not r[m]['overlap_bit_errors']
                            for m in ('whole','stream')),'pure')
                continue
            w,c,a,b = rank([(row[0],row[1],z) for row,z in zip(rows,values,strict=True)],range(180))
            require(a[1] and b[1],'undefined')
            passed = a[2]>0.5 and b[2]>0.5
            print(key,w,c,a[:2],b[:2],round(float(a[2]),5),round(float(b[2]),5),passed)
            good += int(passed)
    print('passing',good,'advance',good==9)


if __name__=='__main__':
    run(*sys.argv[1:])
