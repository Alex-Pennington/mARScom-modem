# SPDX-License-Identifier: GPL-3.0-or-later
"""Attribute native vetoes to bit projection, gain training or finger
choice. Hold received correlations, timing and proposed words fixed."""
import numpy as np
from ridge518 import panel, repair, capture, inputs, read, digits, decide, held

trial = [((a,b,c,s,i,i),i) for a,b,c,s,i in [
    (5182006,5181023,5183001,-1,6), (5182388,5181429,5183005,2,8),
    (5152585,5151157,5183008,3,7), (5172141,5171190,5183009,2,6)]]
cases = trial + panel + [(repair,7)]


def evidence(corr, used, stock, candidate, width=8, common=False, omit=None):
    idx = np.arange(40)
    w = np.maximum(width+1-abs(idx[:,None]-idx),0).astype(float)
    np.fill_diagonal(w,0)
    if common:
        w[:,stock!=candidate] = 0
    if omit is not None:
        w[:,omit] = 0
    if np.any(w.sum(1)==0):
        return None
    w /= w.sum(1,keepdims=True)
    g = w @ corr[idx,:,candidate]
    M = (corr*(g.conj()*used)[:,:,None]).real.sum(1)
    a,b,c,d = M.T
    soft = np.stack([np.maximum(a,b)-np.maximum(c,d),
                     np.maximum(a,c)-np.maximum(b,d)],axis=1)
    def signs(x):
        return 1-2*np.stack([x.astype(int)>>1,x.astype(int)&1],axis=1)
    bit = ((signs(candidate)-signs(stock))*soft).sum(1)
    joint = M[idx,candidate]-M[idx,stock]
    return np.array([bit/np.abs(soft).sum(),joint/np.ptp(M,axis=1).sum()])


def deletion(corr,used,s,d):
    full = evidence(corr,used,s,d)[1]
    omit = np.array([evidence(corr,used,s,d,omit=k)[1] for k in range(40)])
    return np.array([full.sum()-full,omit.sum(1),omit.sum(1)-omit.diagonal()])


def check(t,i):
    z,adj = capture(t,i)
    native = read(t,i)
    j,label,gaps = decide(inputs(z),adj,native)
    if j is None:
        print(t[0],t[2],i,label,flush=True)
        return
    _,_,corr,used = native
    center = np.zeros_like(used)
    center[:,7] = True
    s,d = z.d[z.ini],z.d[j]
    obs = []
    for mask in (used,center):
        x = evidence(corr,mask,s,d)
        assert abs(x[0].sum()-held(corr,mask,s,d)[1]) < 1e-10
        obs.extend(x.sum(1))
    counts = [int((s!=d).sum()),int(used.sum()-40)]
    common = evidence(corr,used,s,d,common=True)
    gaps2 = deletion(corr,used,s,d)
    print(t[0],t[2],i,label,int(z.errors[z.ini]),int(z.errors[j]),counts,
          np.round(obs,6).tolist(),None if common is None else common.sum(1).round(6).tolist(),
          np.round(gaps,6).tolist(),gaps2.min(1).round(6).tolist(),
          gaps2.argmin(1).tolist(),flush=True)


if __name__=='__main__':
    for key,block in cases:
        check(key,block)
