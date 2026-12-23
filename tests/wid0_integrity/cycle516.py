# SPDX-License-Identifier: GPL-3.0-or-later
"""Does changing training with the opponent produce inconsistent rankings?
Test all triples in the top 16. Then freeze RAKE training on the same
anchor pair for the entire shortlist. No fallback at unsupported bins."""
from shared516 import shared, fresh, cases, previous, cached, inputs, shift, offsets, existing, np, read
from train516 import metric

def fixed(corr,used,d):
    # Freeze the gain on symbols shared by #1 and #2 at this timing.
    idx=np.arange(40)
    W=np.maximum(9-abs(idx[:,None]-idx),0).astype(float)
    np.fill_diagonal(W,0)
    W[:,d[0]!=d[1]]=0
    missing=W.sum(axis=1)==0
    W/=np.maximum(1,W.sum(axis=1,keepdims=True))
    g=W@corr[idx,:,d[0]]
    a,b,c,e=(corr*(g.conj()*used)[:,:,None]).real.sum(1).T
    soft=np.column_stack([np.maximum(a,b)-np.maximum(c,e),
                          np.maximum(a,c)-np.maximum(b,e)]).ravel()
    scores=metric(d,soft)
    assert abs(scores[0]-scores[1]-shared(corr,used,d[1],d[0])[1])<1e-12
    return scores,int(missing.sum())

def run(t,i):
    z,adj=previous(t[2]) if t[2]==5137003 else cached(t,i)
    _,_,corr,used=read(t,i)
    v=inputs(z)
    bank=shift(v)
    for k in offsets(v,adj,bank)[1:]:
        order=existing(v,bank(k))[1].argsort()[::-1][:16]
        d=v.d[order]
        won=np.zeros((16,16),int)
        for a in range(16):
            for b in range(a):
                n,gap=shared(corr,used,d[b],d[a])
                if n and gap:won[a,b],won[b,a]=int(gap>0),int(gap<0)
        triples=won@won@won
        complete=won+won.T
        scores,missing=fixed(corr,used,d)
        first=np.argmax(scores)
        print(t[2],i,'cycles/complete, through winner',int(np.trace(triples)//3),
              int(np.trace(complete@complete@complete)//6),int(triples[0,0]),
              'fixed missing, best rank, errors',missing,int(first+1),int(z.errors[order[first]]),
              'outrank #1',(np.flatnonzero(scores>scores[0])+1).tolist(),flush=True)

if __name__=='__main__':
    for t,i in fresh+[cases[j] for j in (0,2,3,4)]+[((5136108,5135113,5137003,3,8,8),8)]:run(t,i)
