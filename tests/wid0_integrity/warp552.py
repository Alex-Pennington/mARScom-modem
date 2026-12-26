# SPDX-License-Identifier: GPL-3.0-or-later
"""Diagnose within-word clock drift after profiling shared gains.
Use the fixed matched half covariance and clean simulator alternatives.
Receiver estimation must remain separate.
"""
import numpy as np
from scipy.optimize import least_squares
from dataclasses import replace
from time import process_time
from tangent552 import (fixture, weight, pulse_pair, project, design, times,
                        models, replay, whiten, dissect, cases, shortlist,
                        forecast, anchors, history_scale, TIMINGS)


def analyze(p,z,words,j,phase,lag,idx,L,exact,y):
    fn=pulse_pair(p,z,words,j,phase,lag)
    t=times(z)
    target=whiten(L,exact[:,idx])
    obs=whiten(L,y[idx])
    def design_rows(v):
        waves=fn(v[0],v[1],drift=v[2])
        return np.stack([whiten(L,design(w,t)[idx].T).T for w in waves])
    v0=np.array([phase,lag,0.])
    X=design_rows(v0)
    A=X.reshape(-1,X.shape[-1])
    joint,beta,_=project(A,target.ravel())
    # Analytic clock derivative matches regeneration.
    d=fn(phase,lag,True)*t[None,:,None]/2
    dX=np.stack([whiten(L,design(w,t)[idx].T).T for w in d])
    np.testing.assert_allclose(dX,(design_rows(v0+[0,0,1e-4])-design_rows(v0-[0,0,1e-4]))/2e-4,atol=1e-7,rtol=2e-5)
    deriv=dX.reshape(A.shape)@beta
    j_clock=deriv-project(A,deriv)[0]
    clean_res=target.ravel()-joint
    print('drift tangent samples/word',round(np.vdot(j_clock,clean_res).real/np.vdot(j_clock,j_clock).real,6),flush=True)
    for rows in ([0,1],[0,2],[0,1,2]):
        # An optimistic oracle fit to both exact alternatives, no threshold tuning.
        def residual(v):
            params=v0.copy()
            params[rows]=v
            m=design_rows(params).reshape(A.shape)
            r=target.ravel()-project(m,target.ravel())[0]
            return np.r_[r.real,r.imag]
        sol=least_squares(residual,v0[rows],
                          bounds=(v0[rows]-1.,v0[rows]+1.),max_nfev=35,
                          ftol=1e-9,xtol=1e-9,gtol=1e-8)
        assert sol.success and np.all(sol.active_mask==0)
        v=v0.copy();v[rows]=sol.x
        fit=project(design_rows(v).reshape(A.shape),target.ravel())[0].reshape(target.shape)
        err=target-fit
        print(rows,'params',v.round(7),'pair/diff error',
              round(np.linalg.norm(err)**2,6),round(np.linalg.norm(err[0]-err[1])**2,6),
              'margin',dissect(obs,fit,target).round(6),flush=True)


def run():
    p,group,pool,z,y,f,rot,prior,scale,ph,lag=fixture()
    data=[(p,z,[group[0],int(pool[280])],0,1,10,ph,lag,y,f,rot,prior,scale),
          (p,z,[group[0],group[2]],0,1,12,ph,lag,y,f,rot,prior,scale)]
    for n,p,h,y in cases():
        if n not in (5481005,5481006,5481007):
            continue
        group,support,full=shortlist(p,h,y)
        assert support and full.min()>1e-7
        bank,f,rot,prior=forecast(p,h)
        before,recent,_=anchors(p,h[0][0][0].lag)
        phase,lag=2*recent[0]-before[0],recent[1]
        scale=history_scale(p,*recent,f,prior)
        r,j,s,d={5481005:(2,0,0,2),5481006:(3,2,0,23),5481007:(1,1,0,30)}[n]
        data.append((p,bank[TIMINGS.index(j)],[group[0],group[r]],j,s,d,phase,lag,y[j]*rot,f,rot,prior,scale))
    for p,z,words,j,s,d,phase,lag,y,f,rot,prior,scale in data:
        t=process_time()
        g=replay(replace(p,before=words[0],after=words[1]))[3]
        np.testing.assert_allclose(g[0],g[1],rtol=0,atol=1e-8)
        exact=g[1:,j]*rot
        idx,L=weight(z,models(z,words)[1],f,prior,scale,s,d)
        print(p.seed,(words[0]^words[1]).bit_count(),j,s,d,'base',phase,lag,flush=True)
        analyze(p,z,words,j,phase,lag,idx,L,exact,y)
        print('CPU',round(process_time()-t,3),flush=True)


if __name__=='__main__':
    run()
