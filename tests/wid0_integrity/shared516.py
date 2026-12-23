# SPDX-License-Identifier: GPL-3.0-or-later
"""Challenge the raw consensus winner against stock and both raw runners-up.
Use only common training dibits in each duel. Reject missing local support."""
from swap516 import np,read,cached,cases,digits,inputs,shift,offsets,existing,fresh
from train516 import metric,held,rake
from native516 import capture,folder,previous

def shared(corr,used,x,y):
    i=np.arange(40)
    W=np.maximum(9-abs(i[:,None]-i),0).astype(float)
    np.fill_diagonal(W,0)
    W[:,x!=y]=0
    n=(W[x!=y]>0).sum(axis=1).min()
    if n==0:return 0,0.
    W/=np.maximum(1,W.sum(axis=1,keepdims=True))
    g=W@corr[i,:,x]
    assert np.max(abs(g-W@corr[i,:,y]))<1e-10
    a,b,c,d=(corr*(g.conj()*used)[:,:,None]).real.sum(1).T
    soft=np.column_stack([np.maximum(a,b)-np.maximum(c,d),
                          np.maximum(a,c)-np.maximum(b,d)]).ravel()
    return int(n),float(np.diff(metric([x,y],soft))[0])

def decide(v,adj,native):
    bits,soft,corr,used=native
    first,stock=digits(bits)
    assert np.max(abs(rake(corr,used,first)-soft[1]))<1e-10
    base=np.flatnonzero((v.d[:v.N]==stock).all(1)).item()
    bank=shift(v)
    scores=[existing(v,bank(k))[1] for k in offsets(v,adj,bank)[1:]]
    a,b=[int(s.argmax()) for s in scores]
    if a!=b or a==base:return base,a,'split' if a!=b else 'stock',[]
    tests=[]
    for j in dict.fromkeys([base,*[int(s.argsort()[-2]) for s in scores]]):
        x,y=v.d[j],v.d[a]
        n,margin=shared(corr,used,x,y)
        gaps=held(corr,used,x,y)
        tests.append((j,n,margin,*gaps))
    if min(tests[0][-2:])<=0:label='base'
    elif tests[0][2]<=0:label='shared'
    elif min(q[2] for q in tests)<=0:label='runner'
    else:label='accept'
    return base,a,label,tests

def audit(t,i):
    if t[2] in (5137003,5138004):
        z,adj=previous(t[2])
        if not folder(t).exists():capture(t)
    else:z,adj=cached(t,i)
    base,a,label,tests=decide(inputs(z),adj,read(t,i))
    assert z.ini==base
    print(t[0],t[2],i,int(z.errors[base]),int(z.errors[a]),label,
          [[int(z.errors[j]),n,*np.round(m,6).tolist()] for j,n,*m in tests],flush=True)

if __name__=='__main__':
    for t,i in fresh+cases:audit(t,i)
    for n in (5137003,5138004):audit((5136108,5135113,n,3,8,8),8)
