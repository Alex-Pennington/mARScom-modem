# SPDX-License-Identifier: GPL-3.0-or-later
"""Labelled fixed-list attribution. Freeze the gain on each training
source before changing test samples. Use one observed energy denominator.
Compare nominal ranks and the observed leader against the reference.
"""
from copy import copy
from decompose543 import np, matrix, reference, exact, load, parts
from smooth543 import statistics, times


def scores(z,words):
    samples = np.stack((z.clean[1],z.y[1]),axis=1)
    basis = np.polynomial.legendre.legvander(times(z),2)
    edges = 64*np.arange(41)-z.start
    cuts = np.clip(edges,0,len(samples))
    left = np.maximum(0,edges[:-1]-z.guard)
    right = np.minimum(len(samples),edges[1:]+z.guard)
    held = (np.arange(len(samples))+z.start)//64

    def expand(x):
        return (x[:,:,None]*basis[:,None,:]).reshape(len(samples),6)

    def train(a):
        # Prefix sufficient statistics for both training sources.
        b = np.column_stack((a,samples))
        prefix = np.zeros((len(a)+1,6,8),complex)
        np.cumsum(a.conj()[:,:,None]*b[:,None,:],axis=0,out=prefix[1:])
        kept = prefix[-1]-prefix[right]+prefix[left]
        return np.linalg.solve(kept[:,:,:6],kept[:,:,6:])

    common = train(expand(z.bank.mean(1).sum(0).T))
    v = np.empty((3,len(words),40,2,2))
    for j,w in enumerate(words):
        x = expand(matrix(z,w))
        own = train(x)
        for h,g in enumerate((common,own,(common+own)/2)):
            pred = np.einsum('ij,ijk->ik',x,g[held])
            loss = abs(pred[:,:,None]-samples[:,None,:])**2
            v[h,j] = np.add.reduceat(loss,cuts[:-1],axis=0)
    return v*1000/np.vdot(samples[:,1],samples[:,1]).real


def audit(seed):
    z = load(seed)
    truth = reference(z.s,z.i)
    j = np.flatnonzero(z.words==truth).item()
    v = scores(z,z.words)
    for k,y in enumerate([z.clean,z.y]):
        m = copy(z)
        m.y = y
        scale = np.vdot(y[1],y[1]).real/np.vdot(z.y[1],z.y[1]).real
        np.testing.assert_allclose(v[:,:,:,k,k],statistics(m,z.words)*scale,atol=1e-8,rtol=0)
    total = v.sum(2)
    leaders = total[:,:,1,1].argmin(1)
    _,advantage = exact(z,seed,[truth,*z.words[leaders]])
    print(seed,len(z.words),'ranks CC CT GC GT, nominal leader errors, terms, sum, nats')
    for h,l in enumerate(leaders):
        ranks = 1+(total[h]<total[h,j]-1e-7).sum(0)
        pair = total[h,l]-total[h,j]
        terms = parts(pair)
        np.testing.assert_allclose(terms.sum(),pair[1,1],atol=1e-9,rtol=0)
        print(h,ranks.ravel(),int(truth^z.words[l]).bit_count(),
              np.round(terms,4),round(float(terms.sum()),4),round(float(advantage[h+1]),4),flush=True)


if __name__=='__main__':
    for seed in (5426024,5425041,5425008):
        audit(seed)
