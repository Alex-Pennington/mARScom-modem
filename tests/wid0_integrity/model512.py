# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare frozen oracle failures with receiver-only gain estimation.
Three smooth channel modes from 0.5 Hz two-sigma fading. Compare raw,
0.1 and 0.001 diagonal loading. Reject any control loss, increased
target errors, or failure to recover all three target words.
"""
from white512 import Grid,target,nulls,np,Path,fit,apply,basis,words,oracle,score,controls

def modes(z):
    # Principal functions of the stationary gain, sampled on a 40-bin
    # lattice then extended to each observation by kernel interpolation.
    t=(np.arange(z.count)+z.skip)/4800.
    u=(np.arange(40)+.5)*32/2400.
    def kernel(x):return np.exp(-2*(np.pi*.25*(x[:,None]-u))**2)
    d,v=np.linalg.eigh(kernel(u))
    return (kernel(t)@v[:,-3:]/np.sqrt(d[-3:])).T

def estimated(z,W,templates=None):
    y=apply(z.y[1],W)
    A=basis(z) if templates is None else templates
    B=[apply(A*g,W) for g in modes(z)]
    h=words(z)[:-1]
    gram=np.empty((len(h),3,3),complex)
    for i,U in enumerate(B):
        for j in range(i+1):
            G=U.conj()@B[j].T
            gram[:,i,j]=((h@G)*h).sum(1)
            if i!=j:gram[:,j,i]=gram[:,i,j].conj()
    b=np.stack([h@(U.conj()@y) for U in B],axis=1)
    penalty=2*np.trace(gram,axis1=1,axis2=2).real.mean()/z.count
    g=np.linalg.solve(gram+penalty*np.eye(3),b[:,:,None])[:,:,0]
    s=(b.conj()*g).sum(1).real/np.vdot(y,y).real
    assert np.isfinite(s).all() and np.sum(s==s.max())==1
    return s

def compare(z,filters):
    rows=[]
    A=basis(z)*oracle(z)
    h=words(z)
    for W in filters:
        s=estimated(z,W)
        y=apply(z.y[1],W)
        U=apply(A,W)
        clean=score(h,U,apply(z.y[3],W))
        obs=score(h,U,y)
        idx=obs[:-1].argmax()
        assert z.errors[:-1].min()==0
        rows.append([int(z.errors[idx]),int(z.errors[s.argmax()]),
                     int((s>s[z.errors[:-1]==0].max()).sum()),z.summary(clean)[0]])
    print(z.key,rows,flush=True)

def filters():
    x=nulls(Grid(target,4))[:8]
    return [np.eye(2),fit(x,load=.1),fit(x)]

if __name__=='__main__':
    F=filters()
    for i in (4,5,6):compare(Grid(target,i),F)
    for z in controls():compare(z,F)
