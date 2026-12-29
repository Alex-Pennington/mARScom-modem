"""Constrain one bit at its 35-step rolling decision and rescore both paths."""
from collections import Counter
import sys

from check815 import check, read, unpack, changes, require
from check689 import EDGES
from verify683 import A, B


def forced(u,index,value):
    # A 35-step decision commits i after processing i+34, inclusive.
    states = {0:(0,0)}
    for t in range(index+35):
        a,b = u[2*t:2*t+2]
        nxt = {}
        for s,d,x,y,k in EDGES:
            if s not in states or (t==index and k!=value):
                continue
            cost,path = states[s]
            cost += a*x+b*y
            if d not in nxt or cost<nxt[d][0]:
                nxt[d] = cost,path|(k<<t)
        states = nxt
    best = min(states,key=lambda s:(states[s][0],s))
    cost,path = states[best]
    bits = [(path>>t)&1 for t in range(index+35)]
    require(bits[index]==value,'constraint')
    word = [sum(bits[t-k] for k in taps if k<=t)%2
            for t in range(len(bits)) for taps in (A,B)]
    require(cost==sum(x*y for x,y in zip(word,u[:len(word)],strict=True)),'direct cost')
    return cost,word


def pair(u,v,index,old,new):
    a,b = forced(u,index,old),forced(u,index,new)
    c,d = forced(v,index,old),forced(v,index,new)
    # Old and new are the native stream and remapped file choices.
    require(a[0]<=b[0] and d[0]<=c[0],'observed winner')
    delta = [y-x for x,y in zip(u,v,strict=True)]
    for before,after in ((a,c),(b,d)):
        require(before[0]+sum(x*y for x,y in zip(before[1],delta))>=after[0]
                and after[0]-sum(x*y for x,y in zip(after[1],delta))>=before[0],
                'cross-schedule optimality')
    gap = b[0]-a[0]
    final = d[0]-c[0]
    terms = {j:(y-x)*z for j,(x,y,z) in enumerate(zip(a[1],b[1],delta)) if (y-x)*z}
    moved = Counter(terms.values())
    fixed = gap+sum(k*n for k,n in moved.items())
    print(index,index+34,gap,final,fixed,dict(moved),
          len(changes(a[1],c[1])),len(changes(b[1],d[1])))
    return terms


def analyze(path,prior):
    check(path,prior)
    r, = [r for r in read(path) if r['seed']==8120104 and r['task'].endswith('-noise')]
    b = r['blocks'][7]
    u = sum(b['paths815']['stream_in'],[])
    v = u[:1260]+b['paths815']['alt_in'][0]+u[1440:]
    left,right = [unpack(b['outputs815'][k]) for k in ('stream','whole')]
    require(changes(left,right)=={667,682,684},'positions')
    terms = {i:pair(u,v,i,left[i],right[i]) for i in sorted(changes(left,right))}
    print('shared',terms[667]==terms[682],'overlap with 684',len(terms[667].keys() & terms[684].keys()))


if __name__=='__main__':
    analyze(*sys.argv[1:])
