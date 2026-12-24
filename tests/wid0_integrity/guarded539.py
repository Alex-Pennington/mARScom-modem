# SPDX-License-Identifier: GPL-3.0-or-later
"""Test whether local fits predict unseen intervals on fixed rival pairs.
Use common support across radii. Exclude a Walsh interval and its guards.
"""
import numpy as np
from compact539 import ROOT, grid, patch, project532, paths, block, matrix, unpack
from map529 import word
from audit525 import validate
from evidence539 import observations


def predict(z,x,radius,degree):
    k = np.arange(len(x))+z.start
    legs = np.polynomial.legendre.legvander((k+.5)/1280-1,degree)
    a = (x[:,:,None]*legs[:,None,:]).reshape(len(k),-1)
    out = np.zeros((40,z.y.shape[0]))
    for j in range(40):
        left,right = j*64,(j+1)*64
        guard = (k<left-z.guard)|(k>=right+z.guard)
        train = guard&(k>=left-64*radius)&(k<right+64*radius)
        test = (k>=left)&(k<right)
        g,_,rank,_ = np.linalg.lstsq(a[train],z.y[:,train].T,rcond=None)
        assert rank==a.shape[1]
        out[j] = (abs(z.y[:,test].T-a[test]@g)**2).sum(0)
    if (radius,degree)==(2,0):
        np.testing.assert_allclose(out[:,1]/np.vdot(z.y[1],z.y[1]).real,
                                   validate(z,x,2),rtol=0,atol=1e-10)
    return out


def audit(s,i):
    z = grid(s,i,ROOT,'stock')
    native = block(s,i)[1]
    with patch.object(project532,'paths',lambda q,n:paths(q,2)):
        w = project532.project(z,1)[2]
    truth = word(unpack((ROOT/str(s)/'reference').read_text())[40*i:40*i+40])
    assert w!=native[-1] and truth in (w,native[-1])
    pair = [truth,native[-1] if truth==w else w]
    _,_,clean = observations(s,i,z,pair)
    energy = np.vdot(z.y[1],z.y[1]).real
    z.y = np.stack([clean,z.y[1]])
    print('pair',s,i,flush=True)
    for radius,degree in [(2,0),(3,0),(5,0),(10,0),(40,0),(40,2)]:
        u,v = [predict(z,matrix(z,p),radius,degree) for p in pair]
        diff = (v-u)*1000/energy
        gap = diff.sum(0)
        print(radius,degree,'clean observed',np.round(gap,3),
              'delete best contribution',round(float(gap[1]-diff[:,1].max()),3),flush=True)


if __name__=='__main__':
    for case in [(5390504,2),(5390504,3),(5350501,4),(5350501,5),(5390505,4),(5390506,4)]:
        audit(*case)
