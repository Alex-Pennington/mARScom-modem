# SPDX-License-Identifier: GPL-3.0-or-later
"""Can the direct waveform alone distinguish a partial stock repair
from destruction of a clean block? Same archived pairs, center timing."""
import numpy as np
import fit524
from union524 import pre
from lag523 import held


def one(t,y,first,width,guard):
    k=np.arange(len(y))
    error=0
    for i in range(40):
        lo=i*width-first
        hi=lo+width
        use=(k>=lo-2*width)&(k<hi+2*width)&((k<lo-guard)|(k>=hi+guard))
        test=(k>=lo)&(k<hi)
        gain=np.vdot(t[use],y[use])/np.vdot(t[use],t[use])
        error+=np.sum(abs(y[test]-t[test]*gain)**2)
    return 1-error/(np.vdot(y,y).real+1e-12)


def audit(n):
    data=np.fromfile(pre/f'{n}.grid',complex)
    if not len(data):
        print(n,'no proposal')
        return
    d=fit524.read(n)[0]
    guard=33+abs(d)
    first=(guard+1)//2
    count=((5120-guard-first*2)//192)*96
    v=data.reshape(18,count)
    np.testing.assert_array_equal(v[4:7],v[9:12])
    args=(first,64,guard//2)
    raw=v[[7,8,12,13]].reshape(2,2,count).transpose(0,2,1)
    dual=np.array([1-held(x,x,v[5],*args).sum() for x in raw])
    direct=np.array([one(x[:,0],v[5],*args) for x in raw])
    print(n,d,'dual',dual.round(6).tolist(),'direct',direct.round(6).tolist(),
          'proposal minus refined',round(np.diff(dual).item(),6),round(np.diff(direct).item(),6))


if __name__=='__main__':
    fit524.root=pre
    for n in [4700985,4701030,5240502,5240504,5240506,4710365,5240501,5240503,5240505]:
        audit(n)
