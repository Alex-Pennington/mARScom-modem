# SPDX-License-Identifier: GPL-3.0-or-later
"""Guarded weighted linear scores under all leave-one-interval-out refits.
The 40-by-40 diagonal gives nominal scores before deletion. Block weights
use only the retained contiguous span of each Walsh interval.
"""
from order544 import intervals, matrix, times, whitening, sets, load, np, frequency, reference
from scipy.sparse import csr_matrix
from time import process_time


def weights():
    # Bit 0 removes the right guard, bit 1 the left. Drop each test
    # interval and each omitted interval entirely, even when adjacent.
    test,drop,source = np.indices((40,40,40))
    keep = (test!=source)&(drop!=source)
    trim = ((test==source+1)|(drop==source+1)).astype(int)
    trim += 2*((test==source-1)|(drop==source-1))
    rows = (40*test+drop)[keep]
    cols = (4*source+trim)[keep]
    return csr_matrix((np.ones(len(rows)),(rows,cols)),shape=(1600,160))


def direct(z,f,w,j,k):
    # Independent sample mask and least squares on the retained rows.
    n = len(z.y[1])
    coord = z.start+np.arange(n)
    basis = np.column_stack((np.ones(n),times(z)))
    common = z.bank.mean(1).sum(0).T
    design = np.column_stack([*( (x[:,:,None]*basis[:,None,:]).reshape(n,4)
                                for x in (common,matrix(z,w)) ), z.y[1]])
    keep = np.ones(n,bool)
    for d in (j,k):
        keep &= (coord<64*d-z.guard)|(coord>=64*(d+1)+z.guard)
    rows = []
    for h in range(40):
        where = coord//64==h
        if h!=j:
            where &= keep
        if where.any():
            a = whitening(int(where.sum()),f,.001)@design[where]
            if h==j:
                test = a
            else:
                rows.append(a)
    a = np.vstack(rows)
    g,h = [np.linalg.lstsq(x,a[:,-1],rcond=None)[0] for x in (a[:,:4],a[:,4:8])]
    pred = test[:,4:8]@np.column_stack((g,h,(g+h)/2))
    return (abs(test[:,-1,None]-pred)**2).sum(0)


def nested(z,words,f):
    assert z.guard<32
    operator = weights()
    axes = [0,1,3,4,6]
    chunks = [v[1][...,axes,:][...,axes] for v in intervals(z,words,f,.001,True)]
    def train(gram):
        batch = len(gram)
        features = gram.reshape(batch,160,25).transpose(1,0,2).reshape(160,-1)
        a = (operator@features).reshape(40,40,batch,5,5).transpose(2,0,1,3,4)
        return np.linalg.solve(a[...,:4,:4],a[...,:4,4:])
    shared = train(chunks[-1][-1:])
    chunks[-1] = chunks[-1][:-1]
    energy = chunks[0][0,:,0,4,4].real.sum()
    nominal,deleted = [],[]
    for gram in chunks:
        if not len(gram):
            continue
        test = gram[:,:,0,None]
        own = train(gram)
        losses = []
        for g in (np.broadcast_to(shared,own.shape),own,(own+shared)/2):
            coef = np.concatenate((g,-np.ones_like(g[...,:1,:])),axis=-2)
            losses.append((coef.conj()*(test@coef)).sum((-1,-2)).real)
        v = np.stack(losses)
        if not nominal:
            for j,k in [(0,0),(0,1),(2,0),(18,20),(39,2)]:
                np.testing.assert_allclose(v[:,0,j,k],direct(z,f,words[0],j,k),rtol=1e-9,atol=1e-8)
        diag = v.diagonal(axis1=2,axis2=3)
        nominal.append(diag)
        deleted.append(v.sum(2)-diag)
    return tuple(np.concatenate(a,1)*1000/energy for a in (nominal,deleted))


def select(z,pools,words,f):
    v,refit = nested(z,words,f)
    leaders = v.sum(2).argmin(1)
    j = leaders[0]
    if not np.all(leaders==j):
        return None,'split'
    pick = int(words[j])
    if not all(any(pick in p for p in pools[k::2]) for k in (0,1)):
        return None,'support'
    gap = np.delete(v,j,axis=1)-v[:,j:j+1]
    score = (gap.sum(2)-np.maximum(0,gap.max(2))).min(1)
    full = (np.delete(refit,j,axis=1)-refit[:,j:j+1]).min((1,2))
    print('minima',np.round(score,5),np.round(full,5),flush=True)
    if min(score)<=1e-7:
        return None,'score'
    if min(full)<=1e-7:
        return None,'refit'
    return pick,'pick'


if __name__=='__main__':
    for seed in (5426024,5420605,5425041,5425008,5426002):
        z = load(seed)
        _,_,pools,words,_ = sets(z)
        f = frequency(z.s,z.i,z.rot)
        t = process_time()
        pick,stage = select(z,pools,words,f)
        print(seed,stage,None if pick is None else int(pick^reference(z.s,z.i)).bit_count(),
              round(process_time()-t,3),flush=True)
