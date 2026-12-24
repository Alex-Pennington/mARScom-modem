# SPDX-License-Identifier: GPL-3.0-or-later
"""Pair each timing winner with all top 32 rivals after removing
one interval. Estimate sensitivity of individual payload decisions."""
import numpy as np
from vote520 import panel, payloads, capture, inputs, shift, offsets, rank
from ridge518 import words, modes


def refits(v,A):
    scores,_,penalty = rank(v,A,lambda x:x)
    top = np.argsort(-scores)[:33]
    y = v.y[1]
    power = np.vdot(y,y).real
    X = (words(v)[top] @ A)[:,:,None] * modes(v).T
    edges = np.clip(v.lo,0,v.count)
    assert edges[0]==0 and len(np.unique(edges))==40
    def group(x):
        return np.add.reduceat(x,edges,axis=1)
    gram = group(X.conj()[:,:,:,None]*X[:,:,None,:])
    rhs = group(X.conj()*y[None,:,None])
    held = []
    for p in (penalty,0.):
        G = gram.sum(1,keepdims=True) + p*np.eye(3)
        b = rhs.sum(1,keepdims=True)
        def solve(M,q):
            g = np.linalg.solve(M,q[...,None])[...,0]
            return (q.conj()*g).sum(-1).real/power
        full = solve(G,b)[:,0]
        if p:
            np.testing.assert_allclose(full,scores[top],atol=1e-10,rtol=0)
        leave = solve(G-gram,b-rhs)
        gap = leave[0]-leave[1:]
        k = gap.min(0).argmin()
        ids = np.arange(len(y))
        keep = (ids<edges[k]) | (ids>=np.r_[edges[1:],len(y)][k])
        D = X[:,keep]
        H = D.conj().transpose(0,2,1)
        np.testing.assert_allclose(solve(H@D+p*np.eye(3),H@y[keep]),leave[:,k],atol=1e-10,rtol=0)
        held.append((full,leave))
    return top,held


def challenge(bits,stock,top,full,leave,depth=16):
    # Contrast the leader with its best challenger at each changed bit.
    proposal = bits[top[0]]
    changed = proposal!=stock
    challengers = bits[top[1:depth+1]]
    gaps = full[0]-full[1:depth+1]
    deleted = leave[0]-leave[1:depth+1]
    support = challengers[:,changed]!=proposal[changed]
    scale = np.sqrt(39*np.var(deleted,axis=1))
    assert np.all(scale>0)
    normalized = gaps/scale
    veto = (deleted.min(1)<=0)
    risk = support[veto].any(0)
    return dict(flips=int((deleted.min(0)<=0).sum()), at_risk=int(risk.sum()),
                z=round(float(normalized.min()),4), margin=round(float(gaps.min()),7),
                different=int(support[normalized.argmin()].sum()))


def audit(t,i):
    z,adj = capture(t,i)
    v = inputs(z)
    bits = payloads(v.d[:-1])
    bank = shift(v)
    details = [refits(v,bank(k)) for k in offsets(v,adj,bank)[1:]]
    j = details[0][0][0]
    assert j==details[1][0][0]
    print(t[0],t[2],i,int(z.errors[z.ini]),int(z.errors[j]),int((bits[z.ini]!=bits[j]).sum()),
          [[list(challenge(bits,bits[z.ini],top,*fit).values()) for fit in models]
           for top,models in details],flush=True)


if __name__=='__main__':
    for key,block in panel:
        audit(key,block)
