"""Compare fixed-state truth to a cheaper excursion. No receiver intervention."""
import sys

from check683 import read, require, rival
from truth684 import orient
from verify683 import backward
from repeats685 import ROSTER, WRONG, prior


def limit(x,cap):
    return max(-cap,min(x,cap))


def witness(u):
    cost,start,end,bits = backward(u)
    require((cost,start,end)==rival(u),'direction disagreement')
    require(start==bits[0] and end==bits[-1]+6 and end<90,'boundary')
    flags = orient([1]*180,{630+j for j in bits})
    changed = [x for x,f in zip(u,flags,strict=True) if f<0]
    require(sum(changed)==cost,'metric')
    return cost,bits,flags


def load(path,*previous):
    rows = read(path)
    roster = [(t,s,k) for t,s in ROSTER for k in prior.configure(t,s)[0]]
    require(len({r['pcm'] for r in rows})==len(roster)==15,'inventory')
    old = {x['pcm']:x for p in previous for x in read(p)}
    for r,(task,seed,label) in zip(rows,roster,strict=True):
        require((r['task'],r['seed'],r['label'])==(task,seed,label),'identity')
        b = r['blocks'][7]
        groups = b.pop('repeats')
        if previous:
            require(old[r['pcm']]==r,'prior trace drift')
        require(len(groups)==180 and all(len(g)==4 and all(type(x)==int and abs(x)<=128
                for x in g) for g in groups),'shape')
        require(b['before_finish'] and b['passed'] and
                bool(b['bits'])==((task,seed) in WRONG or label=='step-full'),'cohort')
        require(all(624<=j<720 for j in b['bits']),'carry')
        require([limit(sum(g),127) for g in groups]==b['signed'][:180],'reconstruction')
        yield r,groups


def check(*paths):
    for r,groups in load(*paths):
        b = r['blocks'][7]
        u = b['signed']
        errors = set(b['bits'])
        raw = list(map(sum,groups))
        ref = orient(raw,errors)
        native = orient(u[:180],errors)
        require([limit(x,127) for x in ref]==native,'sign')
        a,bits,flags = witness(native)
        c = witness(ref)[0]
        print(r['seed'],r['task'].split('/')[-1],r['label'],len(errors),
              sum(abs(x)>127 for x in raw),a,c,rival(u)[0],rival(raw+u[180:])[0])
        if a<0:
            # Fix the alternate input sequence, then vary only the cap.
            # A piecewise linear sum has extrema at its breakpoints.
            vals = [x for x,f in zip(ref,flags,strict=True) if f<0 and x]
            knots = sorted(set(map(abs,vals)))
            costs = [sum(limit(x,k) for x in vals) for k in knots]
            if max(costs)<0:
                print('strict all positive caps',len(vals),max(costs),
                      'input flips',[630+i for i in bits])


if __name__=='__main__':
    check(*sys.argv[1:])
