"""Signed decisions versus confidence for the 849 error, offline only."""
import json
from pathlib import Path
from random import Random
import sys

from terms852 import analyze, cap, changes, decode, encode, require, read
from accepted849 import unpack

SEEDS = (8370101,8370102)


def capture(root,path,dest):
    with dest.open('x') as f:
        def save(*fields):
            print(json.dumps(fields),file=f)
        analyze(root,path,save)


def combine(raw):
    return [cap(sum(raw[k:k+4])) for k in range(0,len(raw),4)]


def examine(seed,stock,gain):
    name,truth,support,a,u = stock
    label,other,match,b,v = gain
    require((name,label)==('rx','trial') and truth==other==unpack(Random(seed).randbytes(240))
            and support==match and len(support)==22,'pair')
    require(combine(a)==u[1260:1440] and combine(b)==v[1260:1440],'combine')
    coded = encode(truth)[1260:1440]
    def gap(w):
        return sum((1-2*coded[j])*w[j] for j in support)
    def errors(base,z):
        return changes(decode(base[:1260]+z+base[1440:])[:1920],truth)
    require((gap(combine(a)),gap(combine(b)))==((1282,1862) if seed==SEEDS[0] else (-429,1576)),'gaps')
    bad = errors(u,combine(a))
    require(len(bad)==(0 if seed==SEEDS[0] else 16) and not errors(v,combine(b)),'native')
    for area,selected in [('event',support),('block',range(180))]:
        pos = [4*j+k for j in selected for k in range(4)]
        print(seed,area,'opposite',sum(a[i]*b[i]<0 for i in pos),
              'zero stock/gain',sum(a[i]==0 for i in pos),sum(b[i]==0 for i in pos))
        for base,x,y in [('stock',a,b),('gain',b,a)]:
            for swap in ('sign','opposite','magnitude','both'):
                z = x[:]
                for i in pos:
                    if swap=='opposite':
                        if x[i]*y[i]<0:
                            z[i] = -x[i]
                        continue
                    direction = y[i] if swap!='magnitude' else x[i]
                    size = abs(y[i] if swap!='sign' else x[i])
                    z[i] = ((direction>0)-(direction<0))*size
                w = combine(z)
                errors_pair = [errors(prefix,w) for prefix in (u,v)]
                print(base,swap,gap(w),[(len(e),len(e-bad)) for e in errors_pair])


if __name__=='__main__':
    if sys.argv[1]=='capture':
        capture(*(Path(x).resolve() for x in sys.argv[2:]))
    else:
        rows = read(sys.argv[1])
        require(len(rows)==4,'coverage')
        for i,seed in enumerate(SEEDS):
            examine(seed,*rows[2*i:2*i+2])
