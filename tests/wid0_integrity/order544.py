# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare linear and quadratic gains at the existing guard length.
Apply a separate covariance factor to each retained part of a neighbor
so that no excluded sample enters training. Keep proposal lists fixed.
"""
from weight544 import (np, whitening, matrix, times, closest, load,
                       sets, frequency, reference)
from smooth543 import statistics


def intervals(z,words,f,loading,double=False):
    """Sufficient statistics for whole intervals and both clipped neighbors."""
    edges = 64*np.arange(41)-z.start
    n = len(z.y[1])
    basis = np.polynomial.legendre.legvander(times(z),2)
    filters = {}
    spans = []
    for j in range(40):
        a,b = edges[j:j+2]
        regions = [(a,b),(a,b-z.guard),(a+z.guard,b)]
        if double:
            regions.append((a+z.guard,b-z.guard))
        for k,(lo,hi) in enumerate(regions):
            lo,hi = max(lo,0),min(hi,n)
            if hi<=lo:
                continue
            if hi-lo not in filters:
                filters[hi-lo] = whitening(hi-lo,f,loading)
            spans.append((j,k,lo,hi))
    for start in range(0,len(words)+1,16):
        stop = min(start+16,len(words)+1)
        x = np.stack([matrix(z,words[k]) if k<len(words) else z.bank.mean(1).sum(0).T
                      for k in range(start,stop)])
        a = np.empty((len(x),n,7),complex)
        a[:,:,:6] = (x[:,:,:,None]*basis[:,None,:]).reshape(len(x),n,6)
        a[:,:,6] = z.y[1]
        gram = np.zeros((2,len(x),40,3+int(double),7,7),complex)
        for j,k,lo,hi in spans:
            raw = a[:,lo:hi]
            for mode,b in enumerate((raw,filters[hi-lo]@raw)):
                gram[mode,:,j,k] = b.conj().transpose(0,2,1)@b
        yield gram


def compute(z,words,f,loading=.001):
    blocks = list(intervals(z,words,f,loading))
    sections = np.concatenate(blocks,axis=1)
    test = sections[:,:,:,0]
    idx = np.arange(40)
    far = (abs(idx[:,None]-idx)>1).astype(float)
    train = (far@test.reshape(2,len(words)+1,40,49)).reshape(test.shape)
    train[:,:,1:] += sections[:,:,:-1,1]
    train[:,:,:-1] += sections[:,:,1:,2]
    def evaluate(degree):
        axes = [0,1,3,4,6] if degree==1 else list(range(7))
        gram = train[...,axes,:][...,axes]
        observed = test[:,:-1,...,axes,:][...,axes]
        g = np.linalg.solve(gram[...,:-1,:-1],gram[...,:-1,-1:])
        shared = np.broadcast_to(g[:,-1:],g[:,:-1].shape)
        values = []
        for gain in (shared,g[:,:-1],(shared+g[:,:-1])/2):
            coef = np.concatenate((gain,-np.ones_like(gain[...,:1,:])),axis=-2)
            err = (coef.conj()*(observed@coef)).sum((-1,-2)).real
            values.append(1000*err/observed[:,0,:,-1,-1].real.sum(1)[:,None,None])
        return np.stack(values,axis=1)
    linear,quadratic = evaluate(1),evaluate(2)
    np.testing.assert_allclose(quadratic[0],statistics(z,words),atol=1e-8,rtol=0)
    return linear,quadratic


def audit(seed):
    z = load(seed)
    _,_,pools,words,_ = sets(z)
    f = frequency(z.s,z.i,z.rot)
    fits = compute(z,words,f)
    truth = reference(z.s,z.i)
    for degree,methods in enumerate(fits,1):
        for weighted,values in enumerate(methods):
            result = []
            for v in values:
                j,_,_,gap = closest(v)
                rank = 1+int((v.sum(1)<v[words==truth].sum()-1e-7).sum()) if truth in words else None
                result.append((rank,int(words[j]^truth).bit_count(),round(float(gap),3)))
            print(seed,degree,weighted,result,flush=True)


if __name__=='__main__':
    for seed in (5426024,5420605,5425041,5425008,5426002):
        audit(seed)
