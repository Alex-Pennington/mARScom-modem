# SPDX-License-Identifier: GPL-3.0-or-later
"""Can a common complex multiplier fix transfer while preserving path ratio?
Use identical four-symbol exclusions and full lists for each nested fit.
"""
from transfer536 import (np, times, context, estimate_gains, fixed, matrix,
                         union, translate, EPS, ROOT, word, unpack, estimate)


def refit(z,prior,degree,tied):
    common = z.bank.mean(axis=1).sum(axis=0).T
    sample = z.start+np.arange(z.y.shape[1])
    t = times(z)
    g = np.zeros_like(prior)
    basis = np.polynomial.legendre.legvander(t,degree)
    for j in range(0,40,4):
        lo,hi = j*64,(j+4)*64
        train = (sample<lo-z.guard)|(sample>=hi+z.guard)
        test = (sample>=lo)&(sample<hi)
        if tied:
            for timing,y in enumerate(z.y):
                pred = (common*prior[:,timing].T).sum(1)
                x = pred[:,None]*basis
                coef,_,rank,_ = np.linalg.lstsq(x[train],y[train],rcond=None)
                assert rank==degree+1
                g[:,timing,test] = prior[:,timing,:][:,test]*(basis[test]@coef)
        else:
            g[:,:,test] = estimate_gains(common[train],z.y[:,train],t[train],t[test],degree)
    return g


def run(s,i):
    r,band,pair,ds,base,prior,z,left = context(s,i)
    delay = estimate(r)[-1][1]
    assert delay in ds
    words = union(z,base,band,r.frequency,pair)
    z = translate(z,band,r.frequency,delay)
    left = translate(left,band,r.frequency,delay)
    u = times(left)-2
    use = u > -1.5
    tail = estimate_gains(matrix(left,prior[0])[use],left.y[:,use],u[use],times(z),0)
    results = {}
    for tied in (True,False):
        for degree in range(3):
            gains = refit(z,tail,degree,tied)
            results[tied,degree] = fixed(z,words,gains)
    truth = word(unpack((ROOT/str(s)/'reference').read_text())[i*40:i*40+40])
    for key,v in results.items():
        b = v[words==base[1]][0]
        gap = b-v[words!=base[1]].max(0)
        print(s,key,'refined rank',1+(v>b+EPS).sum(0),
              'margin',np.round(1000*gap,3),'winner errors',
              [int(w^truth).bit_count() for w in words[v.argmax(0)]],flush=True)


if __name__=='__main__':
    for s,i in [(5350503,5),(5302203,2),(5350502,5),(5310204,3)]:
        run(s,i)
