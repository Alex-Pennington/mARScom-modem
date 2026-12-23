# SPDX-License-Identifier: GPL-3.0-or-later
"""Stress the shortlist and robustness of its first shared-training duel.
Reuse captured lists only. Missing support is counted separately."""
from shared516 import shared, fresh, cases, previous, cached, inputs, shift, offsets, existing, np, read
from train516 import metric

def stability(corr,used,x,y):
    idx=np.arange(40)
    same=x==y
    W=np.maximum(9-abs(idx[:,None]-idx),0).astype(float)
    np.fill_diagonal(W,0)
    W[:,~same]=0
    weights=W[None]*np.vstack([np.ones(40),1-np.eye(40)[same]])[:,None,:]
    unsupported=(weights[:,~same].sum(2)==0).any(1)
    weights/=np.maximum(1,weights.sum(2,keepdims=True))
    g=weights@corr[idx,:,x]
    m=np.einsum('iof,bio,io->bif',corr,g.conj(),used).real
    a,b,c,d=m.transpose(2,0,1)
    soft=np.stack([np.maximum(a,b)-np.maximum(c,d),
                   np.maximum(a,c)-np.maximum(b,d)],axis=2).reshape(len(g),80)
    gaps=np.array([np.diff(metric([x,y],s))[0] for s in soft])
    assert not unsupported[0] and abs(gaps[0]-shared(corr,used,x,y)[1])<1e-12
    return int(same.sum()),np.flatnonzero(same)[unsupported[1:]].tolist(),np.flatnonzero(same)[
        ~unsupported[1:] & ((gaps[1:]>0)!=(gaps[0]>0))].tolist()

def run(t,i):
    z,adj=previous(t[2]) if t[2]==5137003 else cached(t,i)
    _,_,corr,used=read(t,i)
    v=inputs(z)
    bank=shift(v)
    order=[existing(v,bank(k))[1].argsort()[::-1][:16] for k in offsets(v,adj,bank)[1:]]
    a=order[0][0]
    assert a==order[1][0] and a!=z.ini
    tests={j:shared(corr,used,v.d[j],v.d[a]) for j in set(np.ravel(order)) if j!=a}
    for row in order:
        failures=[r for r,j in enumerate(row[1:],2) if tests[j][0] and tests[j][1]<=0]
        no_support=[r for r,j in enumerate(row[1:],2) if not tests[j][0]]
        j=row[1]
        print(t[2],i,'errors',int(z.errors[a]),int(z.errors[j]),'loses',failures,'unscored',no_support,
              'runner shared, unsupported, flip',stability(corr,used,v.d[j],v.d[a]),flush=True)

if __name__=='__main__':
    for t,i in fresh+[cases[j] for j in (0,2,3,4)]+[((5136108,5135113,5137003,3,8,8),8)]:run(t,i)
