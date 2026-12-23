# SPDX-License-Identifier: GPL-3.0-or-later
"""Counterfactuals at fixed RAKE selections and timing. Compare a
candidate to stock under both word-conditioned gain estimates.
Labels are read only when reporting ranks and errors."""
from native516 import np, read, cached, cases, digits, fixture
from compare515 import inputs, shift, offsets, existing

def metric(d,soft):
    d=np.asarray(d,dtype=int)
    signs=1-2*np.stack([d>>1,d&1],axis=-1)
    return signs.reshape(-1,80)@soft/np.abs(soft).sum()

def rake(corr,used,train):
    # Reconstruct the native triangular +/-8 fit including exclusion.
    idx=np.arange(40)
    weight=np.maximum(9-abs(idx[:,None]-idx),0).astype(float)
    np.fill_diagonal(weight,0)
    weight/=weight.sum(axis=1,keepdims=True)
    g=weight@corr[idx,:,train]
    m=(corr*(g.conj()*used)[:,:,None]).real.sum(axis=1)
    a,b,c,d=m.T
    return np.column_stack([np.maximum(a,b)-np.maximum(c,d),
                            np.maximum(a,c)-np.maximum(b,d)]).ravel()

def held(corr,used,stock,proposal):
    pair=np.stack([stock,proposal])
    return [float(np.diff(metric(pair,rake(corr,used,t)))[0]) for t in pair]

def audit(t,i):
    z,adj=cached(t,i)
    view=inputs(z)
    b,soft,corr,used=read(t,i)
    initial,stock=digits(b)
    assert np.array_equal(stock,view.d[z.ini])
    error=np.max(abs(rake(corr,used,initial)-soft[1]))
    assert error<1e-10
    score=[metric(view.d[:-1],v) for v in soft]
    def place(s,j):return int((s>s[j]+1e-12).sum())+1
    truth=np.flatnonzero(z.errors[:-1]==0).tolist()
    assert len(truth)<=1
    ref=np.unpackbits(np.frombuffer(bytes.fromhex(fixture(t[0])),dtype=np.uint8)).astype(int)
    first_errors=int((np.roll(b[0],6)!=ref[i*40:i*40+40]).sum())
    print(t[0],t[2],i,'N',z.N,'first/stock errors',first_errors,int(z.errors[z.ini]),
          'extra fingers',int(used.sum()-40),'replay max',float(error),flush=True)
    bank=shift(view)
    for k in offsets(view,adj,bank)[1:]:
        winner,s=existing(view,bank(k))
        rival=np.argmax(np.where(np.arange(z.N)==z.ini,-np.inf,s))
        ix=[z.ini,rival,*truth]
        ranks=[[place(row,j) for j in ix] for row in [*score,s]]
        gap=[v[rival]-v[z.ini] for v in [*score,s]]
        print('advance',round(float(k),5),'rival errors',int(z.errors[rival]),
              'ranks',ranks,'gaps first/refined/raw/stock-trained/rival-trained',
              np.round(gap+held(corr,used,stock,view.d[rival]),7).tolist(),flush=True)

if __name__=='__main__':
    for t,i in cases:audit(t,i)
