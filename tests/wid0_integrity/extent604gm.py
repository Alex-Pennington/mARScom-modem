# SPDX-License-Identifier: GPL-3.0-or-later
"""Minimum oracle correction size at fixed bit scores, with rival certificates."""
from itertools import combinations
from third604gl import solve,check,matched,soft_bits,report,h,np
from force604gk import signs


def excluded(target,w,soft):
    # Use the cyclic parity check in trellis order, independent of search scores.
    if check(w,soft)-check(target,soft)<=1e-8:
        raise ValueError('a strict wrong winner is required')
    return frozenset(np.flatnonzero(h.labels(w)==h.labels(target)).tolist())


def classify(target,soft,choices,certificates):
    labels=h.labels(target)
    exact=set()
    calls=0
    for indices in choices:
        if any(m.issuperset(indices) for m in certificates.values()):
            continue
        calls+=1
        w,gap=solve(soft,labels,indices)
        if w!=target:
            assert abs(check(target,soft)-check(w,soft)-gap)<1e-8
            certificates[w]=excluded(target,w,soft)
            assert certificates[w].issuperset(indices)
        else:
            # Penalize truth at every unconstrained coded bit. A tie or a
            # near-tie could otherwise be hidden by deterministic traceback.
            other,_=solve(soft-1e-5*signs(labels),labels,indices)
            if other!=target:
                raise ValueError('unresolved tie or insufficient separation')
            exact.add(indices)
    # Reconstruct all disqualified subsets from the final rival set, including
    # those found later. Every exclusion must be witnessed, every success clear.
    blocked=set()
    for w in certificates:
        matches=excluded(target,w,soft)
        blocked.update(combinations(sorted(matches),len(choices[0])))
    assert blocked.isdisjoint(exact) and set(choices)-blocked==exact
    return exact,calls


def minimum(target,frames,cap=3):
    history=[{} for _ in frames]
    for k in range(1,cap+1):
        choices=list(combinations(range(40),k))
        success=[]
        for (name,soft),certs in zip(frames,history):
            exact,calls=classify(target,soft,choices,certs)
            print(name,k,'total',len(choices),'exact',len(exact),'calls',calls,
                  'witnesses',len(certs),'examples',sorted(exact)[:6],flush=True)
            success.append(exact)
        common=set.intersection(*success)
        print('common',k,len(common),sorted(common)[:12],flush=True)
        if common:
            print('with 17, 33, both',sum(17 in pos for pos in common),
                  sum(33 in pos for pos in common),sum({17,33}<=set(pos) for pos in common))
            print('incidence',[(j,n) for j in range(40) if (n:=sum(j in pos for pos in common))])
            return k,common
    return None,set()


def evaluate(seed,record):
    if seed not in (4801966,4808102):
        return
    target,_,_,corr,used,raw=record
    frames=[(name,soft_bits(matched(z,used,h.labels(target))))
            for name,z in [('native',corr),('flat',raw)]]
    print(seed,flush=True)
    k,common=minimum(target,frames)
    if seed==4808102:
        assert k==1 and (17,) in common
    else:
        assert k==3 and len(common)==67 and all(not {17,33}<=set(pos) for pos in common)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(evaluate)
