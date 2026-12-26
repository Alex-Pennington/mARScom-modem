# SPDX-License-Identifier: GPL-3.0-or-later
"""Does guarded prediction on a previous agreed word select gain order?
Also test only common Walsh components at the target as a diagnostic.
Never use target decisions, truth, decoder suffix or the final marker.
"""
from delay545 import (archive, CASES, BANDS, grid, passes, shifted, times, np,
                      matrix, profile)
from weight544 import whitening


def improvement(z,x,y,f):
    coord = z.start+np.arange(len(y))
    t = times(z)
    a = np.column_stack((x,x*t[:,None],y))
    filters = {}
    def span(mask):
        n = mask.sum()
        if n not in filters:
            filters[n] = whitening(n,f,.001)
        return filters[n]@a[mask]
    errors = []
    energy = 0.
    for j in range(40):
        test = span(coord//64==j)
        energy += np.linalg.norm(test[:,-1])**2
        keep = (coord<64*j-z.guard)|(coord>=64*(j+1)+z.guard)
        train = np.vstack([span(mask) for q in range(40)
                           if (mask:=keep&(coord//64==q)).any()])
        def error(k):
            g,_,rank,_ = np.linalg.lstsq(train[:,:k],train[:,4],rcond=None)
            assert rank==k
            return np.linalg.norm(test[:,4]-test[:,:k]@g)**2
        errors.append(error(2)-error(4))
    return np.array(errors)*1000/energy


def test(s,i,seed):
    folder,r,fits = archive(s,seed)
    b,_,d,_,_ = fits[-1]
    assert all(t[0]==b for t in fits)
    prev = grid(s,i-1,folder,'stock')
    z = grid(s,i,folder,'stock')
    agreed = passes(s,i-1,folder,'stock')
    assert len(set(agreed))==1
    def model(q,lag):
        return shifted(q,BANDS[b],r.frequency,lag,0)
    hz,_,_ = profile(matrix(model(prev,d),agreed[0]),prev.y[1],times(prev),2,np.arange(-24,25)/8)
    assert abs(hz)<3
    def diff(q,x):
        rot = np.exp(-2j*np.pi*hz*times(q)*1280/4800)
        return improvement(q,x,q.y[1]*rot,r.frequency+hz)
    lags = sorted({float(k) for t in fits for k in t[1:3]})
    gaps = []
    for lag in lags:
        gaps.append([diff(prev,matrix(model(prev,lag),agreed[0])),
                     diff(z,model(z,lag).bank.mean(1).sum(0).T)])
    gaps = np.array(gaps)
    v = gaps.sum(2)
    deleted = v[:,:,None]-gaps
    print(seed,'previous word and target common, positive favors linear',
          np.round(v,4),'min,max drop-only',np.round(
              [deleted.min((0,2)),deleted.max((0,2))],4),flush=True)


if __name__=='__main__':
    for case in CASES:
        test(*case)
