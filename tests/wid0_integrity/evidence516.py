# SPDX-License-Identifier: GPL-3.0-or-later
"""Does accounting for gain uncertainty change raw-list selection?
Assume white complex noise and the existing fixed ridge penalty.
This is a model check on cached data, not a calibrated likelihood."""
from shared516 import read, fresh, cases, previous, cached, inputs, shift, offsets, np
from spectrum513 import rank,modes,words

def evidence(v,A):
    s,_,p=rank(v,A,lambda x:x)
    h=words(v)[:-1]
    B=[A*g for g in modes(v)]
    gram=np.empty((len(h),3,3),complex)
    for i in range(3):
        for j in range(i+1):
            gram[:,i,j]=((h@(B[i].conj()@B[j].T))*h).sum(1)
            gram[:,j,i]=gram[:,i,j].conj()
    sign,det=np.linalg.slogdet(np.eye(3)+gram/p)
    assert np.max(abs(sign-1))<1e-10 and np.all(s<1)
    fit=-v.count*np.log1p(-s)
    e=fit-det
    for j in set([s.argmax(),e.argmax(),s.argsort()[-2]]):
        X=(modes(v)*(h[j]@A)).T
        y=v.y[1]
        u,r,_=np.linalg.svd(X,full_matrices=False)
        fraction=1-np.sum(abs(u.conj().T@y)**2*(r*r/(r*r+p)))/np.vdot(y,y).real
        check=-v.count*np.log(fraction)-np.log1p(r*r/p).sum()
        assert abs(check-e[j])<1e-8
    return s,fit,det,e

def run(t,i):
    z,adj=previous(t[2]) if t[2] in (5137003,5138004) else cached(t,i)
    v=inputs(z)
    bank=shift(v)
    for k in offsets(v,adj,bank)[1:]:
        s,f,d,e=evidence(v,bank(k))
        b,a=s.argsort()[-2:]
        j=e.argmax()
        print(t[0],t[2],i,'raw/evidence errors',int(z.errors[a]),int(z.errors[j]),
              'fit/det/net vs raw #2',np.round([x[a]-x[b] for x in [f,d,e]],6).tolist(),
              'same',bool(a==j),flush=True)

if __name__=='__main__':
    for t,i in fresh+cases+[((5136108,5135113,n,3,8,8),8) for n in (5137003,5138004)]:run(t,i)
