# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed-order whitening on cached locked grids. Fit only on block 4
unit nulls 5120001..8. Require lower lag 1..12 RMS on holdout, repair
block 4 and preserve 5,6 plus eight exact controls. Oracle diagnostic.
"""
from null512 import Grid,target,nulls,np,Path

def corr(x,p=12):
    r=np.array([(x[:,i:]*x[:,:x.shape[1]-i].conj()).sum() for i in range(p+1)])
    return r/r[0]

def fit(x,p=12,load=.001):
    r=corr(x,p)
    idx=np.arange(p+1)
    lag=idx[:,None]-idx
    R=np.where(lag>=0,r[abs(lag)],r[abs(lag)].conj())
    L=np.linalg.cholesky(R+load*np.eye(p+1))
    return np.linalg.inv(L)

def apply(x,W):
    p=len(W)-1
    y=np.zeros_like(x)
    for k,w in enumerate(W[-1,::-1]):
        y[...,k:]+=w*x[...,:x.shape[-1]-k]
    y[...,:p]=x[...,:p]@W[:p,:p].T
    return y

def validate(x,W):
    def measure(a):
        v=abs(corr(a)[1:])
        return np.sqrt(np.mean(v*v)),v.max()
    a,b=measure(x),measure(apply(x,W))
    print('lag RMS and max',np.round([a,b],6).tolist(),flush=True)
    return b[0]<a[0]

def basis(z):
    a=np.zeros((40,4,z.count),complex)
    for i,(sl,bank) in enumerate(z.bank):a[i,:,sl]=bank
    return a.reshape(160,-1)

def words(z):
    h=np.zeros((z.N+1,160))
    h[np.arange(len(h))[:,None],np.arange(40)*4+z.d]=1
    return h

def oracle(z):
    ev=z.parts(4)[1]
    e=ev[0,-1].real
    g=ev[4,-1]/np.where(e>0,e,1)
    return g[(np.arange(z.count)+z.skip)//z.w]

def score(h,A,y):
    # Quadratic form avoids filtering every candidate separately.
    G=(A.conj()@A.T).real
    b=2*(A.conj()@y).real
    return ((b-h@G)*h).sum(1)/np.vdot(y,y).real

def compare(z,W):
    y=z.y[1]
    A=basis(z)*oracle(z)
    h=words(z)
    a=score(h,A,y)
    b=score(h,apply(A,W),apply(y,W))
    bad=(a[:-1]>a[-1])&(z.errors[:-1]>0)
    changes=[(int(z.errors[i]),round(float(a[i]-a[-1]),7),round(float(b[i]-b[-1]),7))
             for i in np.flatnonzero(bad)]
    print(z.key,z.summary(a),z.summary(b),changes[:4],flush=True)
    return a,b

def controls():
    for p in sorted(Path('grid510/private').iterdir()):
        i,f,n,s,r=map(int,p.name.split('-',4))
        if i==6 and s in (5101117,5107175,5107106,5107189) or s==5101136 and r==8:
            z=Grid((s,f,n,r),i)
            assert z.errors[z.ini]==0
            yield z

if __name__=='__main__':
    z=Grid(target,4)
    W=fit(nulls(z)[:8])
    for i in (4,5,6):
        g=z if i==4 else Grid(target,i)
        assert validate(nulls(g)[8:],W)
        a,b=compare(g,W)
        if i==4:assert g.summary(a)==[3,9,9,0.001693967]
    n=0
    for g in controls():
        compare(g,W)
        n+=1
    assert n==8
