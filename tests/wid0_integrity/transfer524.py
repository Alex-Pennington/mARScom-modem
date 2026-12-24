# SPDX-License-Identifier: GPL-3.0-or-later
"""Conditional falsification only. Freeze the criterion before changing
payloads on the short-delay and single-path channels. Preserve endpoints."""
import fit524
from union524 import pre,jobs,check
from close524 import heldout, basis, read
from guard524 import allow
import numpy as np


def close(seed):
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
    np.testing.assert_allclose(single,fit524.profile(v,one)[0][:,0].sum(1),atol=1e-10,rtol=0)
    joint=heldout(v,np.stack(models))
    selected=np.array(lags)[joint[:,0].astype(int)]
    delta=(single-joint[:,1])/(abs(v)**2).sum()
    return selected,delta


def result(seed):
    if not (pre/f'{seed}.pre').stat().st_size:
        print(seed,'no measured delay')
        return
    chosen,improvement=close(seed)
    # A close fit must stay strictly inside the scanned range,
    # agree to one quarter sample across folds and beat one path overall.
    signal=(abs(chosen).min()>4 and abs(chosen).max()<7.75
            and np.ptp(chosen)<=.25 and improvement.sum()>0)
    print(seed,'allow old, with close evidence',int(allow(seed)),int(allow(seed) or signal),flush=True)


if __name__=='__main__':
    fit524.root=pre
    inputs=list(jobs())
    for j in range(6):
        seed=5240501+j
        t=inputs[364 if j%2==0 else 1029].copy()
        if j%2==0:
            t[0]+=10000
        check(t,0,seed)
        result(seed)
