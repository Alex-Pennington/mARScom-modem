# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-hoc preamble analysis only. Select the signed secondary lag and
each frame's timing from training chips. Keep a 32-sample gap on both sides.
Do not feed back any data or edit the receiver."""
import numpy as np
from delay531 import dest,profile,root
import fit524


def scan(seed,inner=8):
    if not (dest/f'{seed}.ok').exists():
        profile(seed)
    assert (dest/f'{seed}.ok').read_text()==(root/str(seed)/'ready').read_text()
    data=np.fromfile(dest/f'{seed}.pre')
    m,n,s,_,_,delay=map(int,data[:6])
    assert (n,s,delay)==(288,4,0)
    chips=data[71:71+2*n].view(complex)
    frames=data[71+2*n:].reshape(m,1+2*n*s)[:,1:].copy().view(complex)
    assert inner==8
    lags=np.r_[-31:1-inner,inner:32]
    k,one,two=fit524.basis(chips,0)
    y=frames[:,k].T
    base=one[0,:,:,0]
    # Reuse the same pulse at shifted indices without periodic wraparound.
    # fit524 leaves 104 samples at each edge. Build each spacing on that fixed support.
    echo=np.stack([fit524.basis(chips,d)[2][4,:,:,1] for d in lags])
    # Let the null account for a short response spanning one chip either
    # side of the direct component. Both models fit the same nuisance terms.
    left,right=[fit524.basis(chips,d)[2][4,:,:,1] for d in (-4,4)]
    one=np.stack([base,left,right],axis=-1)[None]
    x=np.concatenate([np.broadcast_to(one,(len(lags),*one.shape[1:])),echo[...,None]],axis=3)
    chosen=[]
    gains=[]
    axis=np.arange(len(k))
    for test in np.split(axis,4):
        train=(axis<test[0]-32)|(axis>test[-1]+32)
        def predict(A):
            B=A[:,:,train]
            H=B.conj().swapaxes(-1,-2)
            co=np.linalg.solve(H@B,H@y[train])
            rss=(abs(y[train]-B@co)**2).sum(-2)
            clocks=rss.argmin(1)
            j=rss.min(axis=1).sum(1).argmin()
            err=0.
            for f,h in enumerate(clocks[j]):
                b=A[j,h,train]
                v=np.linalg.lstsq(b,y[train,f],rcond=None)[0]
                np.testing.assert_allclose(v,co[j,h,:,f],rtol=0,atol=1e-10)
                err+=float(np.linalg.norm(y[test,f]-A[j,h,test]@v)**2)
            return j,err
        _,a=predict(one)
        j,b=predict(x)
        chosen.append(int(lags[j]))
        gains.append(1000*(a-b)/np.linalg.norm(y)**2)
    ok=len(set(chosen))==1 and min(gains)>0
    print(seed,chosen,np.round(gains,3),ok,flush=True)
    return chosen[0] if ok else 0



if __name__=='__main__':
    for s in [5310209,5302207,5311203,5320602,5320603,5321201,5321202,5321203,
              5321204,5310207,5310202,5311201,5320607]:
        scan(s)
