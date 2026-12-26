# SPDX-License-Identifier: GPL-3.0-or-later
"""Nested guarded interval omissions. Keep proposals, alignment and rotation
fixed. Exclude the union of guarded test and deleted intervals from training.
"""
from support543 import sets
from smooth543 import statistics
from time import process_time
from decompose543 import load, CASES, closest, np, reference, matrix
from transfer536 import times
from refit536 import digits


def omit(z, words, nominal):
    t = times(z)
    basis = np.polynomial.legendre.legvander(t,2)
    n = len(t)
    k = z.start+np.arange(n)
    edges = np.arange(41)*64
    def spans(delta):
        return np.clip(edges+delta-z.start,0,n)
    cuts = np.unique(np.concatenate([spans(a) for a in (-z.guard, 0, z.guard)]))
    def loc(delta):
        return np.searchsorted(cuts, spans(delta))
    def stats(x):
        a = (x[:,:,:,None]*basis[:,None,:]).reshape(len(x),n,6)
        b = np.concatenate((a, np.broadcast_to(z.y[1,:,None], (len(x),n,1))), axis=2)
        result = np.empty((len(x), len(cuts),6,7),complex)
        result[:,0] = 0
        for j,(lo,hi) in enumerate(zip(cuts,cuts[1:])):
            result[:,j+1] = result[:,j]+a[:,lo:hi].conj().transpose(0,2,1)@b[:,lo:hi]
        return result
    left = loc(-z.guard)[:-1]
    right = loc(z.guard)[1:]
    lo = np.maximum(left[:,None], left[None,:])
    hi = np.maximum(lo,np.minimum(right[:,None],right[None,:]))

    def fit(a):
        removed = a[:,right]-a[:,left]
        train = a[:,-1:,None]-removed[:,:,None]-removed[:,None,:]+a[:,hi]-a[:,lo]
        return np.linalg.solve(train[...,:6],train[...,6:])

    common = z.bank.mean(1).sum(0).T
    shared = fit(stats(common[None]))
    encoded = digits((words[:,None]>>np.arange(40))&1)
    spans_used = []
    for row in z.bank:
        ix = np.flatnonzero(row.any((0,1)))
        spans_used.append(slice(ix[0],ix[-1]+1))
    energy = np.add.reduceat(abs(z.y[1])**2,spans(0)[:-1])
    result = []
    for start in range(0,len(words),8):
        group = encoded[start:start+8]
        samples = np.zeros((len(group),2,n),complex)
        for j,sl in enumerate(spans_used):
            samples[:,:,sl] += z.bank[j,group[:,j],:,sl]
        full = stats(samples.transpose(0,2,1))
        own = fit(full)
        test = np.diff(full[:,loc(0)],axis=1)[:,:,None]
        values = []
        for g in (shared,own,(shared+own)/2):
            err = test[...,:6]@g-2*test[...,6:]
            values.append((g.conj()*err).sum((-2,-1)).real+energy[None,:,None])
        held = np.stack(values)*1000/energy.sum()
        diagonal = held.diagonal(axis1=2,axis2=3)
        np.testing.assert_allclose(diagonal,nominal[:,start:start+len(group)],rtol=0,atol=1e-8)
        result.append(held.sum(2)-diagonal)
    v = np.concatenate(result,1)
    # Independent sample mask and direct QR/SVD check at the worst deletions.
    for h, leader in enumerate(nominal.sum(2).argmin(1)):
        gap = v[h]-v[h,leader]
        gap[leader] = np.inf
        rival, drop = np.unravel_index(gap.argmin(),gap.shape)
        for index in (leader, rival):
            x = matrix(z, words[index])
            direct = np.zeros(3)
            for j in range(40):
                if j == drop:
                    continue
                keep = ((k<64*j-z.guard)|(k>=64*(j+1)+z.guard))
                keep &= ((k<64*drop-z.guard)|(k>=64*(drop+1)+z.guard))
                test = (k>=64*j)&(k<64*(j+1))
                def expand(a):
                    return (a[:,:,None]*basis[:,None,:]).reshape(n,6)
                g0, g1 = [np.linalg.lstsq(expand(a)[keep], z.y[1,keep], rcond=None)[0]
                          for a in (common,x)]
                pred = expand(x)[test]@np.stack([g0,g1,(g0+g1)/2],axis=1)
                direct += (abs(z.y[1,test,None]-pred)**2).sum(0)
            np.testing.assert_allclose(v[:,index,drop],direct*1000/energy.sum(),atol=1e-8,rtol=0)
    return v


def audit(seed):
    z = load(seed)
    _, _, pools, words, _ = sets(z)
    t = process_time()
    nominal = statistics(z,words)
    v = omit(z,words,nominal)
    truth = reference(z.s,z.i)
    err = lambda j: int(words[j]^truth).bit_count()
    print(seed, len(words), 'CPU', round(process_time()-t,3))
    for h, leader in enumerate(nominal.sum(2).argmin(1)):
        gap = v[h]-v[h,leader]
        gap[leader] = np.inf
        rival, drop = np.unravel_index(gap.argmin(),gap.shape)
        print(h, err(leader), err(rival), drop, round(float(gap.min()),5),
              'nonpositive',int((gap.min(0)<=0).sum()),flush=True)


if __name__ == '__main__':
    for _,_,seeds in CASES:
        for seed in seeds:
            audit(seed)
