# SPDX-License-Identifier: GPL-3.0-or-later
"""Conditional ablation of real carrier/noise covariance, same fixed lock.

No candidate is admitted by this diagnostic; clock and geometry remain oracle.
"""
from dataclasses import replace
from time import process_time
from functools import lru_cache
import numpy as np
from tangent552 import fixture, weight, models, replay
from transfer554 import previous, results, vector
from operator554 import Physical
from cov538 import response, covariance
from channel542 import generate, sample

@lru_cache(None)
def impulse():
    return generate(['impulse'])[1][0]

class Noise:
    def __init__(self,coords,f,rot):
        h=impulse()
        self.kernel,undo,t=response(h,coords[0],f,len(coords))
        np.testing.assert_allclose(coords,t,rtol=0,atol=1e-8)
        self.coords=t
        self.phase=rot/undo
        cov=covariance(self.kernel)
        self.norm=np.trace(cov[0])
        self.c=np.concatenate([cov/self.norm,np.zeros((1,2,2))])

    def cov(self,rows):
        k=np.asarray(rows)
        d=k[:,None]-k
        v=self.c[np.minimum(abs(d),len(self.c)-1)]
        v=np.where((d<0)[:,:,None,None],v.swapaxes(2,3),v)
        z=self.phase[k]
        Q=np.stack([np.stack([z.real,-z.imag],1),np.stack([z.imag,z.real],1)],1)
        # C_ij = Q_i C_i-j Q_j^T, in stacked real/imag order.
        M=np.einsum('iab,ijbc,jdc->aidj',Q,v,Q,optimize=True).reshape(2*len(k),2*len(k))
        M[np.diag_indices_from(M)]+=.0005
        return M

    def check(self,f,rot):
        # Construct the exact restricted linear white-noise operator and
        # independently check dot products, including off-diagonal blocks.
        rows=np.array([0,1,3,13,34,97,401,len(self.coords)-1])
        G=np.zeros((len(rows),96000),complex)
        indices=np.floor(self.coords[rows]).astype(int)[:,None]+33-np.arange(len(self.kernel))
        assert indices.min()>=0 and indices.max()<G.shape[1]
        G[np.arange(len(rows))[:,None],indices]=self.kernel*self.phase[rows,None]
        X=vector(G)
        R=X@X.T/self.norm+.0005*np.eye(len(X))
        np.testing.assert_allclose(R,self.cov(rows),atol=1e-12)
        raw,base=generate([5541001])
        exact=sample(base[0],f,self.coords)*rot
        np.testing.assert_allclose(G@raw[0],exact[rows],atol=1e-8,rtol=0)
        print('real covariance operator validated, max sample error',
              np.max(abs(G@raw[0]-exact[rows])),flush=True)


def run():
    p,group,pool,z,y,f,rot,prior,scale,_,_=fixture()
    src=None
    for rival,drop in [(int(pool[280]),10),(int(pool[280]),40),(group[2],12),(group[2],17)]:
        start=process_time()
        words=[group[0],rival]
        x,_,_,g,cf,t=replay(replace(p,before=words[0],after=words[1]))
        exact=g[1:,0]*rot
        idx,L=weight(z,models(z,words)[1],f,prior,scale,1,drop)
        op=Physical(p,z,x.shape[1],t[0],cf,rot)
        noise=Noise(t[0],cf,rot)
        if src is None:
            noise.check(cf,rot)
            src=(previous(p,rot,f,x.shape[1]),previous(p,rot,f,x.shape[1],Noise))
            print('scale circular / real',src[0][-1],src[1][-1],flush=True)
        A=[op.columns(w,image=True) for w in words]
        for label,history,real_training in [('score-only',src[0],False),('full-real',src[1],True)]:
            a,b=results(z,A,y,exact,f,*history,1,drop,L,idx,noise,real_training)
            print((words[0]^words[1]).bit_count(),drop,label,'frozen',a.round(6),
                  'matched',b.round(6),'CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
