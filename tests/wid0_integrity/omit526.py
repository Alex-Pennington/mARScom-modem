# SPDX-License-Identifier: GPL-3.0-or-later
"""Does one Walsh interval decide a direct quadratic overwrite?
Fixed list audit only. Retain stock on any leave-one-interval disagreement."""
import os
import numpy as np
from route526 import trials,run,root,read,profile
from trend526 import basis,templates


def gather():
    for t,order,seed in list(trials('fresh'))[:6]:
        if t[8]!='single':
            continue
        os.environ.update(PAYLOAD524=str(seed),OUT525=str(root/str(seed)),SHIFT524='0')
        path=root/str(seed)
        digest,_,_=run([*t[:-1],'023'],order,path,exe=root/'probe')
        path.unlink()
        print('trace',seed,digest[:16],flush=True)


def leave(z,w):
    y=z.y[1]
    V=basis((np.arange(len(y))+z.start+.5)/1280-1)
    pairs=(V[:,:,None]*V[:,None,:]).reshape(len(y),9)
    edges=np.clip(np.arange(41)*64-z.start,0,len(y))
    out=[]
    for j in range(0,len(w),96):
        x=templates(z,w[j:j+96])
        gram=[]
        rhs=[]
        for lo,hi in zip(edges[:-1],edges[1:]):
            gram.append((abs(x[:,lo:hi])**2)@pairs[lo:hi])
            rhs.append(x[:,lo:hi].conj()@(y[lo:hi,None]*V[lo:hi]))
        def drop(p):
            a=np.stack(p)
            return np.concatenate([np.zeros_like(a[:1]),-a])+a.sum(0)
        G=drop(gram).reshape(41,len(x),3,3)
        r=drop(rhs)
        b=np.linalg.solve(G,r[:,:,:,None])[...,0]
        out.append((r.conj()*b).sum(2).real)
    return np.concatenate(out,axis=1)


def inspect(z):
    w=np.unique(z.ranked[:,0].astype(np.int64))
    s=leave(z,w)
    np.testing.assert_allclose(s[0],profile(z,w,z.y[1:2])[0],atol=1e-9,rtol=1e-10)
    k=s.argmax(1)
    best=w[k[0]]
    gap=np.diff(np.sort(s[0])[-2:]).item()/np.vdot(z.y[1],z.y[1]).real
    rank=1+int((s[0]>s[0,w==z.truth].item()).sum()) if z.truth in w else None
    changes=np.flatnonzero(k[1:]!=k[0])
    print(z.seed,int(z.full[1]),'reference rank',rank,'initial stock profile stable errors',
          [(int(a)^z.truth).bit_count() for a in (z.initial,z.stock,best,z.stock if len(changes) else best)],
          'gap',round(gap,7),'flips',changes.tolist(),'reference wins',int((w[k[1:]]==z.truth).sum()),flush=True)


if __name__=='__main__':
    gather()
    for seed,index in [(5260101,1),(5260102,6),(5260104,1),(5260105,6),(5250108,1),
                       (5240504,1),(5240502,1),(5250109,1),(4700985,6),(4701030,1),
                       (4710365,0),(5250110,0)]:
        if (root/f'{seed}.{index}.3').exists():
            inspect(read(seed,index))
