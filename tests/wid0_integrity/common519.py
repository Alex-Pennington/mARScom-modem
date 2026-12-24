# SPDX-License-Identifier: GPL-3.0-or-later
"""Partition the four-dimensional prediction error into its projection
on (1,1,1,1)/2 and the three orthogonal contrasts. Keep every gain
fixed during that projection. Also try fitting from the sum alone."""
from clean519 import targets, get_clean
from boundary519 import gain, partial, cases, capture, read, decide, inputs
from own519 import weights, reductions, terms
import numpy as np


def split(corr, used, a, b):
    idx = np.arange(40)
    active = used.any(0)
    y = corr[:,active]
    mask = used[:,active]
    total = y.sum(-1)
    w = weights()
    ga,gb = (w @ y[idx,:,d] for d in (a,b))
    scale = np.sum(abs(y[mask])**2)
    common = (((abs(total-ga)**2 - abs(total-gb)**2)*mask).sum(-1)/4)/scale
    full = terms(corr, used, a, b)[-1]
    shared = 2*((w @ total).conj()*(y[idx,:,b]-y[idx,:,a])*mask).real.sum(-1)/scale
    # Verify the complement directly in the centered measurement space.
    def centered(d,g):
        x = y-y.mean(-1,keepdims=True)
        ref = np.eye(4)[d]-.25
        residual = x-g[0,:,:,None]*ref[:,None,:]
        return (abs(residual[mask])**2).sum()/scale
    assert abs(centered(a,ga)-centered(b,gb)-(full-common)[0].sum())<1e-12
    return np.array([full,common,full-common,shared])


def audit(t,i):
    z, adj = capture(t,i)
    native = read(t,i)
    j, _, gaps = decide(inputs(z),adj,native)
    if j is None:
        return
    pairs = [('edit',z.ini,j)]
    if (t,i) in targets and z.errors[j]:
        pairs.append(('truth',j,np.flatnonzero(z.errors[:-1]==0).item()))
    for name,a,b in pairs:
        for source in (['observed','clean'] if (t,i) in targets else ['observed']):
            y = native[2] if source=='observed' else get_clean(t,i)
            scores = split(y,native[3],z.d[a],z.d[b])
            minimum = [reductions(row)[1].min() for row in scores]
            print(t[0],t[2],i,name,source,int(z.errors[a]),int(z.errors[b]),
                  'LS',min(gaps)>0,'gaps',scores[:,0].sum(1).round(7).tolist(),
                  'minima',np.round(minimum,7).tolist(),flush=True)


if __name__=='__main__':
    for key,block in [partial,gain,*cases]:
        audit(key,block)
