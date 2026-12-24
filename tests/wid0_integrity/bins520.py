# SPDX-License-Identifier: GPL-3.0-or-later
"""Localize missing-word pruning to observed Walsh bins. For the
diagnostic only, ask whether the true start would retain truth."""
import numpy as np
from origin520 import digits, get_clean, weights, payloads, read, capture, fresh, gain
from list514 import outputs
from missing520 import count


def within(bits,soft,width=24):
    start = int(bits[-6:] @ (1<<np.arange(5,-1,-1)))
    reg = sum(np.roll(bits,j)<<j for j in range(7))
    state = np.arange(64)
    pred = (state[:,None]>>1)+[0,32]
    step = 2*pred+(state[:,None]&1)
    signs = 1-2*np.array(outputs(np.arange(128)))
    L = soft[:,np.arange(80)*11%80].reshape(-1,40,2)
    branch = L@signs
    target = branch[:,np.arange(40),reg].sum(1)
    scores = np.full((len(soft),64,width),-np.inf)
    scores[:,start,0] = 0
    for j in range(40):
        v = scores[:,pred]+branch[:,j,step,None]
        scores = np.partition(v.reshape(len(soft),64,-1),width,axis=2)[:,:,width:]
    return 1+(scores[:,start]>target[:,None]+1e-11*np.abs(soft).sum(1)[:,None]).sum(1)


def maxlog(m):
    a,b,c,d = m.T
    return np.stack([np.maximum(a,b)-np.maximum(c,d),
                     np.maximum(a,c)-np.maximum(b,d)],axis=1)


def fix_partner(m,d):
    k = np.arange(len(d))
    low,high = d&1,d&2
    return np.stack([m[k,low]-m[k,low+2],m[k,high]-m[k,high+1]],axis=1)


def inspect(t,i):
    z,_ = capture(t,i)
    bits,soft,corr,used = read(t,i)
    first,stock = digits(bits)
    truth = np.roll(payloads(z.d[[-1]])[0].astype(int),-6)
    g = weights()[0] @ corr[np.arange(40),:,first]
    def project(x):
        return (x*(g.conj()*used)[:,:,None]).real.sum(1)
    observed = project(corr)
    ll = maxlog(observed)
    clean = maxlog(project(get_clean(t,i)))
    np.testing.assert_allclose(ll.ravel(),soft[1],atol=1e-10,rtol=0)
    fixed = [fix_partner(observed,d) for d in (first,stock,z.d[-1])]
    changes = np.broadcast_to(ll,(80,40,2)).copy()
    for k in range(40):
        changes[k,k] = clean[k]
        changes[k+40,k] = 0
    matrix = np.array([ll,clean,*fixed,*changes]).reshape(-1,80)
    ranks = within(truth,matrix)
    checks = [count(truth,s) for s in matrix[:5]]
    assert np.array_equal(ranks[:5],np.minimum(checks,25))
    def report(x):
        return [(int(k),int(x[k])) for k in np.flatnonzero(x<=24)]
    print(t[2],i,checks,flush=True)
    if ranks[0]>24:
        print('clean swaps',report(ranks[5:45]),'erasures',report(ranks[45:]),flush=True)


if __name__=='__main__':
    inspect(*fresh[0])
    inspect((5152585,5151157,5153008,2.9,6,7),7)
    inspect(*gain)
