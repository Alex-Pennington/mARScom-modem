"""Independent indexing and least-squares solution for count fixtures."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import json
import numpy as np


def reference(db,seed):
    rng = np.random.default_rng(seed)
    s = np.where(rng.integers(2,size=200008),1.,-1.)
    sigma = np.sqrt(.5/10**(db/10))
    y = .868*s[2:] + .434*s[1:-1] - .241*s[:-2]
    y += sigma*rng.normal(size=200010)[2:-2]
    x = np.lib.stride_tricks.sliding_window_view(y,7)[:,::-1]
    truth = s[5:-3]
    H = np.array([np.roll([.868,.434,-.241,0,0,0,0,0,0],i) for i in range(7)]).T
    def detect(lam):
        w = np.linalg.lstsq(np.vstack((H,lam*np.eye(7))),np.eye(16)[3],rcond=None)[0]
        return np.sign(x@w) != truth
    a,b = detect(0),detect(sigma)
    return dict(db=db,seed=seed,bits=len(x),raw=int((np.sign(y[3:-3])!=truth).sum()),
                zf=int(a.sum()),mmse=int(b.sum()),zf_only=int(sum_fast(a, b)),mmse_only=int(sum_fast(b, a)))


def sum_fast(a,b):
    return a[~b].sum()


cases = [(db,20261218+1000*i+j) for i,db in enumerate([10,16,20]) for j in range(32)]
print(json.dumps({str(seed):reference(db,seed) for db,seed in cases},indent=2,sort_keys=True))
