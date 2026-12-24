# SPDX-License-Identifier: GPL-3.0-or-later
"""Profile the common clock on training chips. Score the relative delay
on four disjoint held-out sections. No payload feedback to the estimate."""
import numpy as np
from scipy.interpolate import CubicSpline
from capture524 import panel, root
from lag523 import held
from preamble523 import peaks

offset=np.arange(-4,5)/4


def read(seed):
    a=np.fromfile(root/f'{seed}.pre')
    m,n,s,_,_,d=map(int,a[:6])
    assert s==4 and n==288 and d
    pos=6+16*s+1
    peak=peaks(a[6:pos],d)
    chips=a[pos:pos+2*n].view(complex)
    frames=a[pos+2*n:].reshape(m,1+2*n*s)
    return d,peak,chips,frames[:,1:].copy().view(complex)


def basis(chips,d):
    # Match the modem's nominal transmit and receive SRRC pulses.
    t=np.arange(-32,33)/4
    b=.35
    h=np.empty_like(t)
    u=t[t!=0]
    h[t!=0]=(np.sin(np.pi*(1-b)*u)+4*b*u*np.cos(np.pi*(1+b)*u))/(np.pi*u*(1-(4*b*u)**2))
    h[t==0]=1-b+4*b/np.pi
    pulse=np.convolve(h,h)/(h@h)
    raw=np.zeros(4*len(chips),complex)
    raw[::4]=chips
    v=np.convolve(raw,pulse)
    f=CubicSpline(np.arange(len(v))-64,v)
    # Leave the unknown neighbouring chips outside both template supports.
    k=np.arange(26*4,len(raw)-26*4)
    x=k[None,:]-offset[:,None]
    one=f(x)[None,:,:,None]
    two=np.stack([np.broadcast_to(one[0,:,:,0],(9,len(x),len(k))),
                  f(x[None,:,:]-d-offset[:,None,None])],-1)
    return k,one,two


def profile(y,A,drift=False):
    # delay, timing, sample, coefficient. One complex gain per path per frame.
    if drift:
        A=np.concatenate([A,A*np.linspace(-1,1,A.shape[2])[None,None,:,None]],axis=3)
    n=y.shape[1]
    k=np.arange(n)
    total=[]
    shifts=[]
    for test in np.split(k,4):
        train=(k<test[0]-32)|(k>test[-1]+32)
        X=A[:,:,train,:]
        Y=y[:,train].T
        coef=np.linalg.pinv(X)@Y
        energy=(abs(Y-X@coef)**2).sum(-2)
        timing=energy.argmin(1)
        err=abs(y[:,test].T-A[:,:,test,:]@coef)**2
        total.append(np.take_along_axis(err.sum(-2),timing[:,None,:],axis=1)[:,0])
        shifts.append(offset[timing])
    return np.array(total),np.array(shifts)


def estimate(seed,drift=False,test=False):
    d,peak,chips,y=read(seed)
    k,one,two=basis(chips,d)
    if test:
        fake=(two[7,3]@np.array([.9-.4j,.3+.7j]))[None,:]
        err,tau=profile(fake,two)
        assert err.sum((0,2)).argmin()==7 and err[:,7].max()<1e-20
        assert (tau[:,7]==offset[3]).all()
        fake=one[0,3,:,0][None,:]
        assert profile(fake,one)[0].max()<1e-20 and profile(fake,two)[0].max()<1e-20
    single,_=profile(y[:,k],one,drift)
    dual,tau=profile(y[:,k],two,drift)
    energy=(abs(y[:,k])**2).sum()
    loss=dual.sum((0,2))/energy
    best=loss.argmin()
    gain=single.sum()/energy-loss[best]
    print(seed,'drift',int(drift),'lags',d,round(peak[2],4) if peak else None,d+offset[best],
          'per frame',d+offset[dual.sum(0).argmin(0)],'gain',round(gain,6),
          'fold gains',np.round((single[:,0]-dual[:,best]).sum(1)/energy,6),
          'loss',np.round(loss,6),'tau',tau[:,best].tolist())
    return d,peak,offset[best],gain


def edits(seed,d):
    raw=np.fromfile(root/f'{seed}.grid',complex)
    lines=(root/f'{seed}.events').read_text().splitlines()
    starts=[i for i,line in enumerate(lines) if line.startswith('edit ')]
    for a,b in zip(starts,starts[1:]+[len(lines)]):
        data=lines[a:b]
        info=data[0].split()
        assert int(info[2])==d
        count,*settings=map(int,next(e for e in data if e.startswith('size ')).split()[1:])
        v,raw=raw[:18*count].reshape(18,count),raw[18*count:]
        np.testing.assert_array_equal(v[4:7],v[9:12])
        templates=np.stack([v[:4],v[[7,8,12,13]],v[14:]]).reshape(3,2,2,count).transpose(0,1,3,2)
        grid=np.array([list(map(float,e.split()[3:])) for e in data
                       if e.startswith('grid ')]).reshape(3,2,2,3)
        def gap(shift):
            assert -1<=shift<=1
            pair=templates[1]+abs(shift)*(templates[2 if shift>=0 else 0]-templates[1])
            x,y=[held(t,t,v[5],*settings) for t in pair]
            return (x-y).sum()
        expected=grid[:,1,1,1]-grid[:,0,1,1]
        np.testing.assert_allclose([gap(i) for i in [-1,0,1]],expected,rtol=0,atol=1e-11)
        assert abs(gap(0)-float(info[6]))<1e-11
        z=grid.transpose(1,2,0,3).reshape(4,9)
        idx=z.argmax(1)
        agree=(idx[0] in (1,7) and (idx==idx[0]).all() and
               ((z==z.max(1)[:,None]).sum(1)==1).all() and expected[idx[0]//3]>0)
        yield info[1],gap,agree
    assert not len(raw)


if __name__=='__main__':
    for seed in panel:
        d,peak,shift,gain=estimate(seed,test=seed==panel[0])
        alt=estimate(seed,drift=True)[2]
        for sym,gap,agree in edits(seed,d):
            print(seed,sym,'integer, parabola, four-score, joint, linear drift',
                  round(gap(0),7),round(gap(peak[2]-d),7),int(agree or gap(0)>0),
                  round(gap(shift),7),round(gap(alt),7))
