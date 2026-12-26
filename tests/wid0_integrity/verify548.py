# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare search to full enumeration with 14 freely varying inputs.
Check true global joint ranks of the two missed families and determine
whether post-pruning competition outside the closing state matters.
"""
from prune548 import (np, rank, fixtures, reference, original, digits,
                      objectives, state_of, process_time)


def check():
    rng = np.random.default_rng(5480001)
    for _ in range(5):
        q = rng.normal(size=(40,4))
        w = int(rng.integers(1<<40))
        candidates = w ^ np.arange(1<<14)
        d = digits((candidates[:,None]>>np.arange(40))&1)
        v,_,u = objectives(q,d)
        for joint,vals in enumerate((v,u)):
            expected = 1+int((vals.sum(1)>vals[0].sum()+1e-8).sum())
            actual,_ = rank(q,w,joint,free=14)
            assert actual==expected,(actual,expected)
    print('ten enumeration checks passed',flush=True)


def global_audit():
    for n,p,h,signal,noise in fixtures(((5410501,5471003),(5410501,5471004))):
        start = process_time()
        pools,raw = original(p,h,signal+noise)
        word = reference(p.seed,4)
        for k in range(n-5471003,8,2):
            q = raw[k]
            # Sum strict outrank counts across disjoint closing states.
            counts = [rank(q,word,True,start=s)[0]-1 for s in range(64)]
            d = digits((np.r_[word,pools[k]][:,None]>>np.arange(40))&1)
            v = q[np.arange(40),d].sum(1)
            post = int((v>v[0]+1e-8).sum())
            assert counts[state_of(word)]==0 and post<=sum(counts)
            print(n,k,'global rank, rank vs 128, gap',1+sum(counts),1+post,
                  round(v[0]-v[1:].max(),6),flush=True)
        print('CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    check()
    global_audit()
