# SPDX-License-Identifier: GPL-3.0-or-later
"""Conditional sign risk for three frozen rivals under exact-channel replay.
Regenerate the real innovation. Compute marginal probabilities analytically.
These correlated tests on selected rivals do not estimate delivery rates.
"""
from dataclasses import replace
from scipy.linalg import solveh_banded
from scipy.special import ndtr
from covariance546 import response, covariance, band, subset, real, LOAD, adjoint
from margin549 import impulse, generate, replay
from challenge549 import cases, shortlist, np, reference, process_time


def test(z,y,signals,coord,f,raw,sd,side):
    kernel,undo,t = response(impulse(),coord[0],f,len(y))
    np.testing.assert_allclose(t,coord,rtol=0,atol=1e-9)
    noise = band(covariance(kernel),len(y))
    rows = np.arange(len(y))
    intervals = (rows+z.start)//64
    held = rows//96%2!=side
    out = []
    for k in [-1,*np.unique(intervals[held])]:
        idx = rows[held&(intervals!=k)]
        a,b,obs = real(np.vstack([signals,y])[:,idx],undo[idx])
        mat = subset(noise,idx)
        mat[0] += LOAD*mat[0].mean()
        v = solveh_banded(mat,a-b,lower=True,overwrite_ab=True)
        u = adjoint(v,idx,t,kernel,len(raw))
        mu = (a-b)@v/2
        seen = (obs-(a+b)/2)@v
        np.testing.assert_allclose(mu+raw@u,seen,rtol=1e-8,atol=1e-8)
        sigma = sd*np.linalg.norm(u)
        out.append((k,mu/sigma,seen/sigma,ndtr(-mu/sigma)))
    v = np.array(out)
    return (v[0,1:].round(6).tolist(),v[v[:,2].argmin()].round(6).tolist(),
            v[v[:,2]<=0,0].astype(int).tolist(),round(v[:,3].max(),6))


def run():
    for n,p,h,y in cases():
        if n not in (5481006,5481007,5471002):
            continue
        start = process_time()
        group,support,base = shortlist(p,h,y)
        assert support and base.min()>1e-7 and group[0]==reference(p.seed,p.block)
        rival = group[{5481006:3,5481007:1,5471002:2}[n]]
        assert (group[0]^rival).bit_count()=={5481006:5,5481007:1,5471002:12}[n]
        _,w,sd,wave,f,t = replay(replace(p,before=group[0],after=rival))
        sd *= 10**.1 if n==5471002 else 1.
        raw = generate([n])[0][0,:len(w)]*sd
        for (z,_,_),j in zip(h[0],(1,0,2)):
            for side in (0,1):
                stats = test(z,y[j],wave[1:,j],t[j],f,raw,sd,side)
                print(n,j,side,*stats,flush=True)
        print(n,'CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
