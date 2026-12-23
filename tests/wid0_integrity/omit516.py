# SPDX-License-Identifier: GPL-3.0-or-later
"""Check sign stability of native candidate-vs-stock soft evidence
under 40 single-symbol omissions. Training and scoring are distinct."""
from train516 import np, read, cached, cases, digits, held, inputs, shift, offsets, existing

def contributions(corr,used,stock,proposal):
    idx=np.arange(40)
    W=np.maximum(9-abs(idx[:,None]-idx),0).astype(float)
    np.fill_diagonal(W,0)
    # Row 0 uses all available neighbors. Subsequent rows delete a
    # single symbol across all training windows, then renormalize.
    mask=np.vstack([np.ones(40),1-np.eye(40)])
    weights=W[None]*mask[:,None,:]
    weights/=weights.sum(axis=2,keepdims=True)
    pair=np.stack([stock,proposal]).astype(int)
    signs=1-2*np.stack([pair>>1,pair&1],axis=2)
    delta=signs[1]-signs[0]
    active=np.flatnonzero(used.any(axis=0))
    values=[]
    for train in pair:
        g=weights@corr[idx,:,train][:,active]
        m=np.einsum('iof,bio,io->bif',corr[:,active],g.conj(),used[:,active]).real
        a,b,c,d=m.transpose(2,0,1)
        soft=np.stack([np.maximum(a,b)-np.maximum(c,d),np.maximum(a,c)-np.maximum(b,d)],axis=2)
        evidence=(soft*delta).sum(axis=2)
        scale=np.abs(soft[0]).sum()
        values.append(np.stack([evidence[0].sum()-evidence[0],evidence[1:].sum(axis=1),
                                (evidence[1:]*mask[1:]).sum(axis=1)])/scale)
    result=np.stack(values)
    base=np.array(held(corr,used,stock,proposal))
    assert np.allclose(result[:,0].sum(axis=1)/39,base,rtol=0,atol=1e-12)
    return base,result

def audit(t,i):
    z,adj=cached(t,i)
    bits,_,corr,used=read(t,i)
    view=inputs(z)
    bank=shift(view)
    ks=offsets(view,adj,bank)[1:]
    scores=[existing(view,bank(k))[1] for k in ks]
    rivals=[int(np.argmax(np.where(np.arange(z.N)==z.ini,-np.inf,s))) for s in scores]
    stock=digits(bits)[1]
    assert np.array_equal(stock,view.d[z.ini])
    for rival in dict.fromkeys(rivals):
        base,r=contributions(corr,used,stock,view.d[rival])
        print(t[0],t[2],i,int(z.errors[z.ini]),int(z.errors[rival]),
              'base',np.round(base,5).tolist(),'minimum',np.round(r.min(2),6).tolist(),
              'nonpositive',(r<=0).sum(2).tolist(),flush=True)

if __name__=='__main__':
    for t,i in cases:audit(t,i)
