# SPDX-License-Identifier: GPL-3.0-or-later
"""Leave each Walsh interval out, refit per-path gains on the rest
with the original penalty. Challenge the winner with the next 15.
Require stability at midpoint timing. Diagnostic only."""
from compare515 import inputs, shift, offsets, np, rank, history, controls, previous
from miss515 import first, last, load, modes, words

def deletion(view,adj):
    bank=shift(view)
    k=offsets(view,adj,bank)[1]
    A=bank(k)
    y=view.y[1]
    s,_,penalty=rank(view,A,lambda a:a)
    top=np.argsort(-s)[:16]
    wave=words(view)[top]@A
    X=wave[:,:,None]*modes(view).T
    edges=np.clip(view.lo,0,view.count)
    assert len(set(edges))==40
    def group(a):return np.add.reduceat(a,edges,axis=1)
    gram=group(X.conj()[:,:,:,None]*X[:,:,None,:])
    cross=group(X.conj()*y[None,:,None])
    def score(G,b):
        g=np.linalg.solve(G+penalty*np.eye(3),b[...,None])[...,0]
        return (b.conj()*g).sum(axis=-1).real/np.vdot(y,y).real
    G=gram.sum(axis=1,keepdims=True)
    b=cross.sum(axis=1,keepdims=True)
    assert np.max(abs(score(G,b)[:,0]-s[top]))<1e-10
    held=score(G-gram,b-cross)
    gaps=held[0]-held[1:].max(axis=0)
    j=gaps.argmin()
    index=np.arange(view.count)
    keep=(index<view.lo[j]) | (index>=view.hi[j])
    D=X[:,keep,:]
    H=D.conj().transpose(0,2,1)
    assert np.max(abs(score(H@D,H@y[keep])-held[:,j]))<1e-10
    return top[0],s[top[0]]-s[top[1]],gaps

def audit(z,adj):
    i,margin,gaps=deletion(inputs(z),adj)
    print(z.key[0],z.key[2],z.key[4],int(z.errors[z.ini]),int(z.errors[i]),
          round(float(margin),8),round(float(gaps.min()),8),np.flatnonzero(gaps<=0).tolist(),flush=True)

if __name__=='__main__':
    for t in (last,first,*history,*controls):
        for i in range(t[4],t[5]+1 if t not in history else t[4]+1):
            audit(*load(t,i))
    for n in (5137003,5138004,5143002):audit(*previous(n))
