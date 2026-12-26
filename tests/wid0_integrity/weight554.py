# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate mean error and predictive weighting on the calibrated model.

Keep the full-real history/training estimator fixed, then remove only
one covariance term at a time. Do not tune a delivery rule on the failure.
"""
from dataclasses import replace
from time import process_time
import numpy as np
from scipy.linalg import cholesky
from tangent552 import fixture, weight, models, replay, whiten
from transfer554 import previous, train, vector, complexvec
from operator554 import Physical
from realnoise554 import Noise


def analyze(A,y,exact,z,f,H,rhs,scale,noise,idx,L,drop):
    arm=[train(z,a,f,H,rhs,1,drop,noise,True) for a in A]
    pred=[];S=[]
    for a,(held,fit,K,offset,cov) in zip(A,arm):
        np.testing.assert_array_equal(held,idx)
        m=len(held);n=len(fit)
        B=vector(a[held])-K@vector(a[fit])
        R=noise.cov(np.r_[held,fit])
        order=np.r_[np.arange(m),np.arange(m)+m+n,np.arange(m,m+n),np.arange(m,m+n)+m+n]
        R=R[np.ix_(order,order)]
        G=.5*B@np.linalg.solve(H,B.T)
        D=np.column_stack([np.eye(2*m),-K])
        V=D@R@D.T
        np.testing.assert_allclose(V+G,cov,atol=1e-8)
        S.append([R[:2*m,:2*m],V,R[:2*m,:2*m]+G,V+G])
        pred.append(complexvec(offset+K@vector(y[fit])))
    pred=np.array(pred);ref=exact[:,idx];obs=y[idx]
    def contrast(pair,center):
        return vector(pair[0]-pair[1]),vector(obs-center.mean(0))
    for name,C in zip(['noise only','propagated training','prior gain','full'],np.mean(S,axis=0)):
        M=cholesky(C*scale,lower=True)
        values=[np.dot(whiten(M,d),whiten(M,v)) for d,v in
                [contrast(pred,pred),contrast(pred,ref),contrast(ref,pred),contrast(ref,ref)]]
        # Real covariance has gain/score factor 2 versus complex scale;
        # using the original scale, half squared-cost contrast is d^T P v.
        np.testing.assert_allclose(values[0],.5*(np.linalg.norm(whiten(M,vector(obs-pred[1])))**2-
                                                np.linalg.norm(whiten(M,vector(obs-pred[0])))**2),atol=1e-8)
        print(name,'pred / exact center / exact delta / both exact',np.round(values,6),flush=True)


def run():
    p,group,pool,z,y,f,rot,prior,scale,_,_=fixture()
    hist=None
    for rival,drop in [(int(pool[280]),10),(group[2],12)]:
        start=process_time()
        words=[group[0],rival]
        x,_,_,g,cf,t=replay(replace(p,before=words[0],after=words[1]))
        exact=g[1:,0]*rot
        idx,L=weight(z,models(z,words)[1],f,prior,scale,1,drop)
        op=Physical(p,z,x.shape[1],t[0],cf,rot)
        if hist is None:
            hist=previous(p,rot,f,x.shape[1],Noise)
        print((words[0]^words[1]).bit_count(),drop,flush=True)
        analyze([op.columns(w,image=True) for w in words],y,exact,z,f,*hist,Noise(t[0],cf,rot),idx,L,drop)
        print('CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
