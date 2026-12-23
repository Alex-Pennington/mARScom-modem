# SPDX-License-Identifier: GPL-3.0-or-later
"""Transfer the central observation before interpolation and derotation.
Freeze the receiving lock, templates, path identities and list penalty.
Cross training and evaluation noise independently on a fixed pair."""
from native516 import cached,folder,np,last,other
from compare515 import inputs,shift,offsets,rank
from miss515 import modes,words

def base(t):
    with (folder(t)/'base').open('rb') as f:
        freq=np.fromfile(f,'f8',1).item()
        noisy,clean=np.fromfile(f,'c16').reshape(2,-1)
    return freq,noisy,clean

def sample(x,freq,t):
    idx=np.floor(t).astype(int)
    assert idx.min()>=0 and idx.max()+1<len(x)
    w=t-idx
    v=x[idx]*(1-w)+x[idx+1]*w
    return v*np.exp(-2j*np.pi*freq*t/9600)

def compare(t,donor):
    z,adj=cached(t,7)
    view=inputs(z)
    bank=shift(view)
    freq,y,clean=base(t)
    _,y2,c2=base(donor)
    assert np.array_equal(clean,c2)
    pos=adj[1][0]+2*np.arange(z.count)
    Y=np.stack([sample(x,freq,pos) for x in [y,y2,clean]])
    assert np.max(abs(Y[[0,2]]-z.y[[1,3]]))<1e-10
    print(t[2],'absolute start and Hz',round(float(pos[0]),7),freq)
    ref=np.flatnonzero(z.errors[:-1]==0).item()
    for k in offsets(view,adj,bank)[1:]:
        A=bank(k)
        s,_,p=rank(view,A,lambda x:x)
        rival=s.argmax()
        assert rival!=ref
        X=(words(view)[[ref,rival]]@A)[:,:,None]*modes(view).T
        H=X.conj().transpose(0,2,1)
        G=np.linalg.solve(H@X+p*np.eye(3),H@Y.T)
        model=X@G
        residual=Y[None,None,:,:]-model.transpose(0,2,1)[:,:,None,:]
        cost=(abs(residual)**2).sum(axis=-1)+p*(abs(G)**2).sum(axis=1)[:,:,None]
        gap=(cost[0]-cost[1])/z.energy[1]
        assert abs(gap[0,0]-(s[rival]-s[ref]))<1e-10
        # With frozen gains only the linear projection changes across columns.
        delta=model[1]-model[0]
        assert np.max(abs(gap-gap[:,2:3]-2*(delta.conj().T@(Y-Y[2]).T).real/z.energy[1]))<1e-10
        print(round(float(k),6),'rival errors',int(z.errors[rival]),'own, other, clean rows and cols',
              np.round(gap,7).tolist(),flush=True)

if __name__=='__main__':
    compare(last,other)
    compare(other,last)
