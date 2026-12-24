# SPDX-License-Identifier: GPL-3.0-or-later
"""One direct gain per interval from the component orthogonal to all
within-window Walsh differences. Fixed timing, no decoded training labels."""
import numpy as np
from rank525 import root,read,interval_stats,matrix


def independent_gain(z):
    a=z.bank[:,:,0]
    mean=a.mean(1).sum(0)
    delta=(a[:,1:]-a[:,:1]).reshape(120,-1)
    gains=[]
    info=[]
    for j in range(40):
        lo=max(0,(j-2)*64-z.start)
        hi=min(len(mean),(j+3)*64-z.start)
        section=slice(lo,hi)
        B=delta[:,section].T
        B=B[:,(B!=0).any(0)]
        u=mean[section]
        v=u-B@np.linalg.lstsq(B,u,rcond=1e-10)[0]
        norm=np.vdot(v,v).real
        assert norm>1e-8
        assert np.max(abs(v.conj()@B))<1e-8*norm
        np.testing.assert_allclose(np.vdot(v,u),norm,atol=1e-8,rtol=0)
        gains.append(np.vdot(v,z.y[1,section])/norm)
        info.append(norm/np.vdot(u,u).real)
    return np.asarray(gains),np.asarray(info)


def predict(z,words,gain):
    energy,rhs=interval_stats(z,words)
    edges=np.clip(np.arange(41)*64-z.start,0,len(z.y[1]))
    norm=np.diff(energy[:,edges],axis=1)
    cross=np.diff(rhs[:,edges],axis=1)
    return (2*(cross*gain.conj()).real-norm*abs(gain)**2).sum(1)/np.vdot(z.y[1],z.y[1]).real


def test(z):
    gain,info=independent_gain(z)
    words=np.unique(z.ranked[:,0].astype(np.int64))
    score=np.concatenate([predict(z,words[i:i+128],gain) for i in range(0,len(words),128)])
    winner=int(words[score.argmax()])
    y=z.y[1]
    index=(np.arange(len(y))+z.start)//64
    error=matrix(z,winner)[:,0]*gain[index]-y
    np.testing.assert_allclose(score.max(),1-np.vdot(error,error).real/np.vdot(y,y).real,atol=1e-10,rtol=0)
    pos=np.flatnonzero(words==z.truth)
    print(z.seed,int(z.full[1]),'refined / projection errors',(z.initial^z.truth).bit_count(),
          (winner^z.truth).bit_count(),'reference rank',1+int((score>score[pos[0]]).sum()) if len(pos) else None,
          'retained common energy',np.round(info.mean(),4),flush=True)


if __name__=='__main__':
    for p in sorted(root.glob('*.*.3')):
        test(read(*map(int,p.name.split('.')[:2])))
