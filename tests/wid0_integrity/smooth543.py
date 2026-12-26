# SPDX-License-Identifier: GPL-3.0-or-later
"""At fixed frequency, hold each Walsh interval and its guard out of
a smooth quadratic gain fit. Compare common-only, word-specific and
equal mixtures of the two predictions, with the candidate set frozen.
"""
from time import process_time
from decompose543 import load, CASES, closest, np, reference, matrix
from transfer536 import times
from refit536 import digits


def statistics(z, words):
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
    def fit(a):
        train = a[:, -1:]-(a[:,loc(z.guard)[1:]]-a[:,loc(-z.guard)[:-1]])
        return np.linalg.solve(train[:,:,:,:6],train[:,:,:,6:])
    common = z.bank.mean(1).sum(0).T
    shared = fit(stats(common[None]))
    encoded = digits((words[:,None]>>np.arange(40))&1)
    spans_used = []
    for row in z.bank:
        ix = np.flatnonzero(row.any((0,1)))
        spans_used.append(slice(ix[0],ix[-1]+1))
    energy = np.add.reduceat(abs(z.y[1])**2,spans(0)[:-1])
    result = []
    for start in range(0,len(words),32):
        group = encoded[start:start+32]
        samples = np.zeros((len(group),2,n),complex)
        for j,sl in enumerate(spans_used):
            samples[:,:,sl] += z.bank[j,group[:,j],:,sl]
        full = stats(samples.transpose(0,2,1))
        own = fit(full)
        test = np.diff(full[:,loc(0)],axis=1)
        values = []
        for g in (shared,own,(shared+own)/2):
            err = test[:,:,:,:6]@g-2*test[:,:,:,6:]
            values.append((g.conj()*err).sum((2,3)).real+energy)
        result.append(np.stack(values))
    v = np.concatenate(result,1)
    # Direct least-squares cross-check on winners and an arbitrary rival.
    for index in {0, *v.sum(2).argmin(1)}:
        x = matrix(z, words[index])
        for j in range(40):
            left, right = j*64, (j+1)*64
            keep = (k<left-z.guard)|(k>=right+z.guard)
            test = (k>=left)&(k<right)
            def expand(a):
                return (a[:,:,None]*basis[:,None,:]).reshape(n,6)
            g0, g1 = [np.linalg.lstsq(expand(a)[keep], z.y[1,keep], rcond=None)[0]
                      for a in (common,x)]
            pred = expand(x)[test]@np.stack([g0,g1,(g0+g1)/2],axis=1)
            direct = (abs(z.y[1,test,None]-pred)**2).sum(0)
            np.testing.assert_allclose(v[:,index,j],direct,atol=1e-8,rtol=0)
    return v*1000/energy.sum()


def audit(seed):
    z = load(seed)
    t = process_time()
    v = statistics(z,z.words)
    truth = reference(z.s,z.i)
    err = lambda j: int(z.words[j]^truth).bit_count()
    print(seed, 'CPU', round(process_time()-t,3), 'truth listed', truth in z.words)
    for name, values in zip(('shared','own','half'),v):
        j, l, k, gap = closest(values)
        print(name, 'errors leader / rival',err(j),err(l),'deleted',k,'margin',round(float(gap),5),flush=True)


if __name__ == '__main__':
    for _,_,seeds in CASES:
        for seed in seeds:
            audit(seed)
