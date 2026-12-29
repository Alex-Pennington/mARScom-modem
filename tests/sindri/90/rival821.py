"""Decompose the escaping 150S error event in identical code coordinates."""
from collections import Counter
import sys

from check813 import check, read, signed, branches, require
from check802 import backward, rival
from check689 import changes, decode


def encode(bits):
    s = 0
    word = []
    for bit in bits:
        s,a,b = branches(s,bit)
        word.extend((a,b))
    return word


def minimum(v):
    best,start,end,path = backward(v)
    require((best,start,end)==rival(v),'trellis')
    return best,start,end,path


def run(center,prior):
    check(center,prior)
    rows = [r for r in read(center)+read(prior) if r['seed']==8120104]
    target, = [r for r in rows if r['task'].endswith('late-noise')]
    b = target['blocks'][7]
    d = b['snapshot']
    bits = set(b['bits'])
    require(bits==changes(d['truth'],d['full'])==changes(d['emitted'],d['truth'][:776])
            and len(bits)==7,'rolling and full')
    reference = encode(d['truth'])
    edits = changes(encode(d['full']),reference)
    require(min(edits)>=1260 and max(edits)<1440,'closed')
    for r in rows:
        x = r['blocks'][7]['snapshot']
        require(x['truth']==d['truth'],'paired')
        u = signed(x['soft'],x['truth'])
        support = {i:u[i] for i in sorted(edits)}
        cost = sum(support.values())
        raw = sum((a-b)*w for a,b,w in zip(encode(d['full']),reference,x['soft'],strict=True))
        require(cost==raw,'cost')
        print(r['task'],cost,minimum(u[1260:1440])[0],dict(Counter(support.values())))
        if r is not target:
            continue
        best,start,end,path = minimum(u[1260:1440])
        require(cost==best and {630+i for i in path}==bits,'closed rival identity')
        print('span',630+start,630+end,'support',[(i-1260,v) for i,v in support.items()])
        for j,w in support.items():
            if w!=min(support.values()):
                continue
            edited = x['soft'].copy()
            edited[j] = 0
            new = minimum(signed(edited,x['truth'])[1260:1440])
            wrong = changes(decode(edited),x['truth'][:776])
            print('erase',j-1260,cost-w,new,sorted(wrong))
            require(new[0]<=cost-w,'upper bound')


if __name__=='__main__':
    run(*sys.argv[1:])
