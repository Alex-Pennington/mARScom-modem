# SPDX-License-Identifier: GPL-3.0-or-later
"""Retrospective timing/lag tangent attribution, fixed matched covariance.
All oracle estimates are confined to diagnosis. No decoder changes.
"""
from dataclasses import replace
from time import process_time
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.linalg import cholesky
from scipy.optimize import minimize
from alignment549 import BAND, read, shifted
from phase537 import chips, pulse
from margin549 import encode, replay
from kernel547 import design, times
from midpoint551 import dissect, probes, cases, shortlist, forecast, anchors, history_scale, models, TIMINGS, reference, whiten
from predictive550 import prior_normal
from attribution550 import operator, covariance
from search548 import inputs

CUT = 1e-10


def pulse_pair(p, z, words, j, phase, lag):
    """Independent spline regeneration on the exact finite digit support."""
    h, peak = pulse(BAND, read(p.seed).frequency)
    coord = 2*(z.start+np.arange(len(z.y[1])))+peak+j-1
    splines = []
    for word in words:
        row = []
        for symbols in chips()[np.arange(40),encode([word])[0]]:
            tx = np.zeros(125,complex)
            tx[::4] = symbols
            v = np.convolve(tx,h)
            row.append(CubicSpline(np.arange(len(v)),v,extrapolate=False))
        splines.append(row)
    def evaluate(ph,d,deriv=False,drift=0.):
        out = np.zeros((len(words),len(coord),2),complex)
        for k, group in enumerate(splines):
            for i, sp in enumerate(group):
                for path, shift in enumerate((ph,ph-d)):
                    u = coord-128*i+shift+drift*times(z)/2
                    keep = (u>=0)&(u<=sp.x[-1])
                    out[k,keep,path] += sp(u[keep],nu=int(deriv))
        return out
    return evaluate


def fixture():
    p,h,y=next((p,h,y) for n,p,h,y in cases() if n==5471002)
    group,support,full=shortlist(p,h,y)
    assert support and full.min()>1e-7 and group[0]==reference(p.seed,p.block)
    pool=inputs(p,h,y)[0]
    assert len(pool)==689 and (group[0]^int(pool[280])).bit_count()==7
    bank,f,rot,prior=forecast(p,h)
    before, recent, _=anchors(p,h[0][0][0].lag)
    phase,lag=2*recent[0]-before[0],recent[1]
    scale=history_scale(p,*recent,f,prior)
    z=bank[TIMINGS.index(0)]
    return p,group,pool,z,y[0]*rot,f,rot,prior,scale,phase,lag


def weight(z,waves,f,prior,scale,side,drop,r=.5):
    C=prior_normal(prior)
    inv=np.linalg.inv(C[:-1,:-1])
    covs=[]
    for wave in waves:
        held,tr,K,_,X=operator(z,wave,side,f,prior,drop)
        M=np.r_[held,tr]
        D=np.column_stack([np.eye(len(held)),-r*K])
        B=D@X[M]
        covs.append(D@covariance(f,M)@D.conj().T+B@inv@B.conj().T)
    return held, cholesky(scale*np.mean(covs,axis=0),lower=True)


def project(A,y):
    beta,_,rank,_=np.linalg.lstsq(A,y,rcond=CUT)
    return A@beta,beta,rank


def tangent(p,z,words,j,phase,lag,idx,L,exact,y):
    fn=pulse_pair(p,z,words,j,phase,lag)
    w0=fn(phase,lag)
    w=np.stack([whiten(L,design(row,times(z))[idx].T).T for row in w0])
    np.testing.assert_allclose(w0,models(shifted(p.z,BAND,read(p.seed).frequency,lag,phase+j-1),words)[1],atol=1e-8)
    dw=fn(phase,lag,True)
    dl=dw.copy()
    dl[:,:,0]=0
    dl[:,:,1]*=-1
    for i,d in enumerate((dw,dl)):
        v=np.array([phase,lag]); x=np.eye(2)[i]*1e-4
        # The finite support endpoints can move across sample rows.
        fd=(fn(*(v+x))-fn(*(v-x)))/2e-4
        np.testing.assert_allclose(d,fd,atol=3e-7,rtol=3e-5)
    o=whiten(L,y[idx])
    target=whiten(L,exact[:,idx])
    A=w.reshape(-1,w.shape[-1])
    joint,beta,rank=project(A,target.ravel())
    err=target.ravel()-joint
    dX=[np.stack([whiten(L,design(row,times(z))[idx].T).T for row in d]).reshape(A.shape) for d in (dw,dl)]
    J=np.column_stack([d@beta-project(A,d@beta)[0] for d in dX])
    np.testing.assert_allclose(A.conj().T@J,0,atol=1e-6)
    diff=lambda t:(t.reshape(target.shape)[0]-t.reshape(target.shape)[1])
    def real(a):
        return np.concatenate([a.real,a.imag],axis=0)
    def report(name,fit):
        residual=target.ravel()-fit
        print(name,'pair err',round(np.vdot(residual,residual).real,6),
              'difference err',round(np.linalg.norm(diff(residual))**2,6),
              'margin',dissect(o,fit.reshape(target.shape),target).round(6),flush=True)
    report('base',joint)
    for sel in ([0],[1],[0,1]):
        # Real offsets. Independent least squares on pair residual and difference.
        for label,jac,err0 in [('pair',J,err),('difference',np.stack([diff(J[:,i]) for i in range(2)],axis=1),diff(err))]:
            step=np.zeros(2)
            step[sel]=np.linalg.lstsq(real(jac[:,sel]),real(err0),rcond=CUT)[0]
            report((label,sel,step.round(6).tolist(),'linear'),joint+J@step)
            ph,d=np.array([phase,lag])+step
            direct=fn(ph,d)
            X=np.stack([whiten(L,design(row,times(z))[idx].T).T for row in direct]).reshape(A.shape)
            report((label,sel,'regenerated'),project(X,target.ravel())[0])
    print('design rank',rank,'Jacobian singular values',np.linalg.svd(real(J),compute_uv=False),flush=True)


def run():
    p,group,pool,z,y,f,rot,prior,scale,phase,lag=fixture()
    for r,drop in [(int(pool[280]),10),(group[2],12),(group[2],17)]:
        start=process_time()
        words=[group[0],r]
        g=replay(replace(p,before=words[0],after=words[1]))[3]
        np.testing.assert_allclose(g[0],g[1],rtol=0,atol=1e-8)
        exact=g[1:,0]*rot
        waves=models(z,words)[1]
        idx,L=weight(z,waves,f,prior,scale,1,drop)
        print('bits',(words[0]^words[1]).bit_count(),'drop',drop,'phase/lag',phase,lag,flush=True)
        tangent(p,z,words,0,phase,lag,idx,L,exact,y)
        print('CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
