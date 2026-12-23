# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate candidate-dependent channel bias from noisy evaluation.
At each bin hold gain fixed across candidates. Diagnostic oracle uses
clean center observations and the correct template. Shadow alternative
uses only shared coded dibits among the first 16 smooth candidates,
excluding pulse tails. Do not add the reference to the search."""
from smooth511 import Grid,np,scores

def check(t):
    z=Grid(t,t[-1])
    ev=z.parts(4)[1]
    sel=ev[0,-1].real>0
    e=ev[0,:,sel].real.T
    b=ev[2,:,sel].T
    g=ev[4,-1,sel]/e[-1]
    if t==(5107032,5106103,5113003,8,4):
        clean=ev[4,:,sel].T
        def gap(v):
            s=(2*(g.conj()*v).real-abs(g)**2*e).sum(1)/z.energy[1]
            return s[:-1]-s[-1]
        c=gap(clean)
        y=gap(b)
        bad=np.flatnonzero((z.errors[:-1]>0)&(y>0))
        assert c[z.errors[:-1]>0].max()<0
        for j in bad[np.argsort(-y[bad])]:
            print('errors, clean gap, noise contribution, crossover amplitude',
                  int(z.errors[j]),float(c[j]),float(y[j]-c[j]),float(-c[j]/(y[j]-c[j])))
    def result(g):
        s=(2*(g.conj()*b).real-abs(g)**2*e).sum(1)/z.energy[1]
        return z.summary(s)
    smooth=list(scores(z))[-1]
    top=np.argsort(-smooth)[:16]
    d=z.d[top]
    use=np.flatnonzero((d==d[0]).all(0))
    weight=np.zeros(40)
    obs=np.zeros(40,complex)
    for i in use:
        sl,bank=z.bank[i]
        l=max(z.lo[i]+z.g,0)
        h=min(z.hi[i]-z.g,z.count)
        if h<=l:continue
        a=bank[d[0,i],l-sl.start:h-sl.start]
        weight[i]=np.vdot(a,a).real
        obs[i]=np.vdot(a,z.y[1,l:h])
    idx=np.flatnonzero(weight)
    assert len(idx)>0
    time=np.arange(40)*32/2400
    K=np.exp(-2*(np.pi*.25*(time[:,None]-time[None,:]))**2)
    penalty=(2*z.energy[1]/z.count)/(z.energy[1]/e[:-1].sum(1).mean())
    estimate=K[:,idx]@np.linalg.solve(K[np.ix_(idx,idx)]+np.diag(penalty/weight[idx]),obs[idx]/weight[idx])
    print(t,int(z.errors[z.ini]),'oracle',result(g),'shared',len(idx),result(estimate[sel]),flush=True)

if __name__=='__main__':
    for s,n,i in [(5107032,5113003,4),(5112060,5108001,4),(5112113,5108001,4),
                  (5107032,5113003,5),(5107032,5113003,6),(5107032,5108001,6)]:
        check((s,5106103,n,8,i))
