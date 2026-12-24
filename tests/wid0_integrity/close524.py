# SPDX-License-Identifier: GPL-3.0-or-later
"""Is the secondary hidden inside the existing eight-sample exclusion?
Use the cached fixed fields only. No change to decoder templates or delay."""
import numpy as np
import fit524
from union524 import pre
from fit524 import read,basis,profile
from guard524 import allow


def heldout(y,models):
    # In each quarter choose one spacing for the burst using training only.
    # Permit common timing and gains to vary by accepted frame.
    k=np.arange(y.shape[1])
    answer=[]
    for test in np.split(k,4):
        train=(k<test[0]-32)|(k>test[-1]+32)
        X=models[:,:,train,:]
        Y=y[:,train].T
        coef=np.linalg.pinv(X)@Y
        energy=(abs(Y-X@coef)**2).sum(-2)
        ix=energy.min(1).sum(1).argmin()
        timing=energy[ix].argmin(0)
        resid=0.
        for j,h in enumerate(timing):
            pred=models[ix,h,test]@coef[ix,h,:,j]
            resid+=np.vdot(y[j,test]-pred,y[j,test]-pred).real
        answer.append((ix,resid))
    return np.array(answer)


def analyze(seed):
    d,_,chips,y=read(seed)
    k,one,_=basis(chips,d)
    models=[]
    lags=[]
    for sign in (-1,1):
        for center in (5,7):
            _,_,grid=basis(chips,sign*center)
            for lag,bank in zip(sign*center+fit524.offset,grid):
                if abs(lag)<8 and lag not in lags:
                    models.append(bank)
                    lags.append(lag)
    assert len(lags)==32
    v=y[:,k]
    single=heldout(v,one)[:,1]
    np.testing.assert_allclose(single,profile(v,one)[0][:,0].sum(1),atol=1e-10,rtol=0)
    joint=heldout(v,np.stack(models))
    selected=np.array(lags)[joint[:,0].astype(int)]
    delta=(single-joint[:,1])/(abs(v)**2).sum()
    print(seed,d,int(allow(seed)),selected.tolist(),np.round(delta,6).tolist(),
          round(delta.sum(),6),int((delta>0).all()),flush=True)


if __name__=='__main__':
    fit524.root=pre
    for n in [4710365,4700083,4700096,4701004,4700985,4701030,4710175,4710420,4710436,4710427]:
        analyze(n)
