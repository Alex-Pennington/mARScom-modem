"""Check native labels, residual coverage and direction of prior-probe ranking."""
from fractions import Fraction
import math
import sys

from probe824 import CASES
from rival821 import encode, read, require, changes


def air(j):
    row = (9*j)%40
    return 40*((j//40-row)%18)+row


def unpack(b):
    obs = b.pop('obs824')
    perm = [air(j) for j in range(720)]
    require(perm==obs['map'] and sorted(perm)==list(range(720)) and
            len(obs['air'])==len(b['raw822'])==720,'permutation')
    p = obs['probe']
    frames = [f for f in range(244,288) if f%36<34]
    require(p[::3]==[(f+1)*40 for f in frames] and len(p)==3*len(frames),'probe coverage')
    q = {}
    for f,n,r in zip(frames,p[1::3],p[2::3],strict=True):
        require(math.isfinite(n) and n>=0 and abs(r-20)<0.01,'power')
        q[f] = n/r
    signs = [1-2*t for t in encode(b['snapshot']['truth'])[1260:1440]]
    rows = []
    for j,x in enumerate(b['raw822']):
        i,k = divmod(j,4)
        a = perm[(i//2)*8+i%2+2*k]
        require(obs['air'][a]==x,'native value')
        f = 252+a//20
        prev = max(t for t in q if t<f)
        rows.append((i,x*signs[i],f,prev,q[prev]))
    return rows,q


def rank(rows,support):
    wrong = [(i,z) for i,x,z in rows if i in support and x<0]
    right = [(i,z) for i,x,z in rows if i in support and x>0]
    def auc(same):
        scores = [int(u>v)*2+int(u==v) for i,u in wrong for j,v in right if not same or i==j]
        return (sum(scores),2*len(scores),Fraction(sum(scores),2*len(scores)) if scores else None)
    return len(wrong),len(right),auc(False),auc(True)


def check(path,prior):
    old = read(prior)
    late, = [r for r in old if r['task'].endswith('late-noise')]
    d = late['blocks'][7]['snapshot']
    support = sorted(i-1260 for i in changes(encode(d['truth']),encode(d['full'])))
    require(len(support)==12 and min(support)>=0 and max(support)<180,'rival')
    print('support',support)
    for r,o,key in zip(read(path),old,CASES,strict=True):
        b = r['blocks'][7]
        rows,q = unpack(b)
        require(r==o and (r['task'],r['seed'])==key and b['snapshot']['truth']==d['truth'],'parity')
        if key[0].endswith('pure'):
            require(all(x>0 for _,x,*_ in rows) and all(r[m]['ok'] and
                    not r[m]['overlap_bit_errors'] for m in ('stream','whole')),'clean')
        print(key[0],rank([(i,x,z) for i,x,f,t,z in rows],support),
              'lagged',sum(f-t>1 and i in support for i,x,f,t,z in rows))


if __name__=='__main__':
    check(*sys.argv[1:])
