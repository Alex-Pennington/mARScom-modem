# SPDX-License-Identifier: GPL-3.0-or-later
"""Hold the control rival fixed. Resolve the leverage of intervals 10 and
12 at original and stress noise. Combined samples are diagnostic only.
"""
from dataclasses import replace
from scipy.linalg import solveh_banded
from risk549 import (response, covariance, band, subset, real, LOAD, adjoint,
                     impulse, generate, replay, cases, shortlist, np, reference)


def run():
    n,p,h,y = next(case for case in cases() if case[0]==5471002)
    group,support,base = shortlist(p,h,y)
    pick,rival = group[0],group[2]
    assert support and base.min()>0 and pick==reference(p.seed,p.block)
    assert (pick^rival).bit_count()==12
    _,w,sd,wave,f,t = replay(replace(p,before=pick,after=rival))
    white = generate([n])[0][0,:len(w)]
    rows = np.arange(y.shape[1])
    interval = (p.z.start+rows)//64
    for j in (1,0,2):
        kernel,undo,_ = response(impulse(),t[j,0],f,len(rows))
        mat = band(covariance(kernel),len(rows))
        for k in (-1,10,12):
            vec = []
            for parity in (0,1,2):
                idx = rows[(interval!=k)&((rows//96%2==parity)|(parity==2))]
                a,b,obs = real(np.vstack([wave[1:,j],y[j]])[:,idx],undo[idx])
                c = subset(mat,idx)
                c[0] += LOAD*c[0].mean()
                v = solveh_banded(c,a-b,lower=True)
                u = adjoint(v,idx,t[j],kernel,len(w))
                mu = (a-b)@v/2
                err = sd*(white@u)
                stressed = mu+10**.1*err
                np.testing.assert_allclose(stressed,(obs-(a+b)/2)@v,atol=1e-8)
                crossing = 20*np.log10(-mu/err) if err<0 else np.inf
                vec.append((mu,err,mu+err,stressed,crossing))
            print(j,k,'even/odd/all',np.round(vec,4).tolist(),flush=True)


if __name__=='__main__':
    run()
