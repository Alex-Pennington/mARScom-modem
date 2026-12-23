# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed central grid, single-path shadow list only. Smooth the
matched-filter outputs using a Gaussian Doppler correlation model.
Assume 0.5 Hz full two-sigma, noise power from total received energy
and 2 samples/chip. Empirical scaling, not calibrated likelihood.
Compare with the same energy projections under constant gain.
Require target repair and retention of every initially correct word.
"""
from grid510 import Grid,np,Path

def scores(z):
    # Exclude the separately injected reference throughout search.
    ev=z.parts(4)[1][:,:-1]
    keep=ev[0].real.mean(axis=0)>0
    e=ev[0].real[:,keep]
    assert e.min()>0
    b=ev[2][:,keep]/np.sqrt(e)
    t=np.flatnonzero(keep)*32/2400
    lag=t[:,None]-t[None,:]
    a=np.sqrt(e.mean(axis=0))
    scale=np.outer(a,a)/e.sum(axis=1).mean()
    noise=2./z.count
    for sigma in (0.,.25):
        K=scale*np.exp(-2*(np.pi*sigma*lag)**2)
        W=np.linalg.solve(K+noise*np.eye(len(t)),K)
        yield (b.conj()*(b@W)).real.sum(axis=1)/z.energy[1]

def report(t):
    z=Grid(t,t[-1])
    print(t,int(z.errors[z.ini]),int(z.errors[:-1].min()),end=' ')
    for s in scores(z):
        assert np.isfinite(s).all() and (s==s.max()).sum()==1
        exact=z.errors[:-1]==0
        print((int(z.errors[s.argmax()]),int((s>s[exact].max()).sum()) if exact.any() else None),end=' ')
    print(flush=True)

if __name__=='__main__':
    for p in sorted(Path('grid510/private').iterdir()):
        i,f,n,s,r=map(int,p.name.split('-',4))
        report((s,f,n,r,i))
