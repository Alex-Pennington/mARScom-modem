# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline fixed-lock waveform attribution, calibrated native operators.

True clock, burst geometry, gain draw and recovered synthetic lock are
diagnostic inputs only. Do not use in any receiver. No new message panel.
"""
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from time import process_time
import subprocess
import numpy as np
from scipy.signal import hilbert, sosfilt
from scipy.interpolate import CubicSpline
from tangent552 import fixture, weight, project, models, replay, whiten, dissect
from kernel547 import design, features, times
from phase537 import chips
from margin549 import encode
from passband533 import sections, FS
from trace529 import root, json

W = 2*np.pi*1800/FS
BAND = (450,2550)
TAPS = np.arange(-15,17)


def pulse():
    t=np.arange(-32,33)/4
    b=.35
    h=np.full_like(t,1-b+4*b/np.pi)
    v=t[t!=0]
    h[t!=0]=(np.sin(np.pi*(1-b)*v)+4*b*v*np.cos(np.pi*(1+b)*v))/(np.pi*v*(1-(4*b*v)**2))
    return h/np.linalg.norm(h)


class Clock:
    def __init__(self,n,ppm):
        ratio=1+ppm*1e-6
        self.t=np.arange(int((n-1)*ratio)+1)/ratio
        i=np.floor(self.t).astype(int)
        q=(self.t-i)*1024
        p=np.floor(q)
        def kernel(ph):
            d=TAPS-ph[:,None]/1024
            return np.sinc(d)*np.i0(9*np.sqrt(np.maximum(0,1-(d/16)**2)))/np.i0(9)
        u=(q-p)[:,None]
        self.coeff=(1-u)*kernel(p)+u*kernel(p+1)
        self.index=i[:,None]+15+TAPS
        self.n=n

    def apply(self,x):
        assert len(x)==self.n
        return (np.pad(x,(15,16))[self.index]*self.coeff).sum(1)


def native_gains(n,seed,order):
    # Exact synthetic fading draw exclusively checks the operator; not a
    # gain estimator. Build the original pinned simulation header only.
    choices=[Path('modem/third_party/m110-modem/src'),Path('../../third_party/m110-modem/src'),
             Path('third_party/m110-modem/src')]
    src=next(x for x in choices if (x/'channel/appe_channel.h').exists())
    code=r'''
#include "channel/appe_channel.h"
#include <iostream>
int main(int argc,char** argv) {
    size_t n=std::stoull(argv[1]);
    uint64_t seed=std::stoull(argv[2]);
    for(int pi:{100,101}){
        appe::Rng rng(seed,pi);
        auto g=appe::fading_gains(n,9600,.5,0,rng);
        std::cout.write((char*)g.data(),g.size()*sizeof(g[0]));
    }
}
'''
    with TemporaryDirectory() as d:
        exe=Path(d)/'gain'
        header=(src/'channel/appe_channel.h').read_text()
        key='cd cnormal() { return cd(normal(), normal()) * std::sqrt(0.5); }'
        assert header.count(key)==1 and order in (1,2)
        expr='cd(a,b)' if order==1 else 'cd(b,a)'
        # The archived fixture enforces evaluation order explicitly;
        # the unmodified compiler's function-argument order may differ.
        header=header.replace(key,'cd cnormal() { double a=normal(); double b=normal(); return '+expr+' * std::sqrt(0.5); }')
        (Path(d)/'channel').mkdir()
        (Path(d)/'channel/appe_channel.h').write_text(header)
        subprocess.run(['g++','-std=c++17','-O2','-I',str(d),'-x','c++','-','-o',str(exe)],
                       input=code.encode(),check=True)
        return np.frombuffer(subprocess.check_output([exe,str(n),str(seed)]),'c16').reshape(2,n)


class Physical:
    def __init__(self,p,z,n,coords,carrier,rot,relative=0):
        spec,self.order,*_=json.loads((root/str(p.seed)/'receiver').read_text())
        seed,_,offset,ppm,delay,power,lo,hi,mode,_=spec
        assert (offset,ppm,power,lo,hi,mode)==(75,20,0,450,2550,'dual')
        self.seed=seed
        # 1920-sample lead, three preamble frames of 18 Walsh symbols,
        # 32 chips per symbol, 4 samples/chip, 40 symbols per data word.
        self.origin=1920+3*18*32*4+p.block*5120
        self.n=n
        nin=round(n/(1+ppm*1e-6))
        while int((nin-1)*(1+ppm*1e-6))+1!=n:
            nin+=1 if int((nin-1)*(1+ppm*1e-6))+1<n else -1
        assert nin%4==0
        self.clock=Clock(nin,ppm)
        assert len(self.clock.t)==n
        self.carrier=np.exp(1j*W*np.arange(n))
        self.txcarrier=np.exp(1j*W*np.arange(nin))
        self.shift=np.exp(2j*np.pi*offset*np.arange(n)/FS)
        # The observed lock's signed lag is negative: direct column is
        # the later physical tap, secondary column is the earlier tap.
        assert z.lag<0
        self.delays=(int(np.floor(delay*FS/1000+.5)),0)
        self.sos=sections(BAND)
        self.h=pulse()
        self.coords=np.asarray(coords)
        self.i=np.floor(coords).astype(int)
        self.u=coords-self.i
        self.derot=np.exp(-2j*np.pi*carrier*coords/FS)*rot
        self.p=p
        self.z=z
        # Each unit of basis time is 2560 native samples; anchor exactly
        # at the observed grid's time rather than on a fitted clean shift.
        self.time=times(z)[0]+(np.arange(n)-coords[0])/2560+relative
        self.gridtime=times(z)+relative
        self.basis=features(self.time)
        self.endbasis=features(self.gridtime)

    def input(self,w,clock=True):
        x=np.zeros(self.clock.n,complex)
        x[self.origin:self.origin+5120:4]=chips()[np.arange(40),encode([w])[0]].ravel()
        v=(np.convolve(x,self.h,'same')*self.txcarrier).real
        a=self.clock.apply(v) if clock else np.pad(v,(0,self.n-len(v)))
        return hilbert(a,1<<(self.n+8192-1).bit_length())[:self.n]

    def paths(self,w,clock=True):
        a=self.input(w,clock)
        return np.stack([np.r_[np.zeros(d,complex),a[:self.n-d]]*self.shift
                         for d in self.delays])

    def base(self,x):
        return np.convolve(sosfilt(self.sos,x)*self.carrier.conj(),self.h,'same')

    def sample(self,x,linear=True):
        if linear:
            v=x[self.i]*(1-self.u)+x[self.i+1]*self.u
        else:
            v=CubicSpline(np.arange(self.n),x)(self.coords)
        return v*self.derot

    def oracle_check(self,words,x,grids):
        # Linear channel maps the *difference* of the two word TXs exactly
        # even though other words are not synthesized. Compare at raw
        # pre-filter output and after actual RX sampling. Fit only the
        # common TX peak scale; known fade is diagnostic.
        g=native_gains(self.n,self.seed,self.order)[::-1]
        delta=self.paths(words[0])-self.paths(words[1])
        pred=(delta*g).sum(0).real/np.sqrt(2)
        truth=x[1]-x[2]
        beta=np.vdot(pred,truth).real/np.vdot(pred,pred).real
        assert beta>0
        d=beta*pred
        err=np.linalg.norm(d-truth)/np.linalg.norm(truth)
        filtered=self.sample(2*self.base(d))
        exact=grids[0]-grids[1]
        out=np.linalg.norm(filtered-exact)/np.linalg.norm(exact)
        print('native operator delta relative raw/grid errors',err,out,flush=True)
        assert err<1e-7 and out<1e-7

    def columns(self,w,clock=True,linear=True,pre=True,image=False):
        pos=[]; neg=[]
        for path in self.paths(w,clock):
            if pre:
                for b in self.basis.T:
                    v=path*b
                    pos.append(self.sample(self.base(v),linear))
                    if image:
                        neg.append(self.sample(self.base(v.conj()),linear))
            else:
                pos.extend((self.sample(self.base(path),linear)[:,None]*self.endbasis).T)
                if image:
                    neg.extend((self.sample(self.base(path.conj()),linear)[:,None]*self.endbasis).T)
        A=np.stack(pos,1)
        if image:
            B=np.stack(neg,1)
            return np.column_stack([A+B,1j*(A-B)])
        return A


def profile(A,clean,obs,L,idx,real=False):
    W=np.stack([whiten(L,a[idx].T).T for a in A])
    target=whiten(L,clean[:,idx])
    X=W.reshape(-1,W.shape[-1])
    if real:
        _,beta,rank=project(np.r_[X.real,X.imag],np.r_[target.ravel().real,target.ravel().imag])
        fitted=(X@beta).reshape(target.shape)
    else:
        fitted,beta,rank=project(X,target.ravel())
        fitted=fitted.reshape(target.shape)
    err=target-fitted
    y=whiten(L,obs[idx])
    return rank,np.linalg.norm(err)**2,np.linalg.norm(err[0]-err[1])**2,dissect(y,fitted,target)


def run():
    p,group,pool,z,y,f,rot,prior,scale,_,_=fixture()
    for rival,drop in [(int(pool[280]),10),(group[2],12),(group[2],17)]:
        start=process_time()
        words=[group[0],rival]
        x,_,_,g,carrier,coords=replay(replace(p,before=words[0],after=words[1]))
        np.testing.assert_allclose(g[0],g[1],atol=1e-8,rtol=0)
        exact=g[1:,0]*rot
        idx,L=weight(z,models(z,words)[1],f,prior,scale,1,drop)
        op=Physical(p,z,x.shape[1],coords[0],carrier,rot)
        print('rival bits, omission, RX fraction',(words[0]^words[1]).bit_count(),drop,op.u[0],flush=True)
        op.oracle_check(words,x,exact)
        for label,clock,linear,pre,image in [
                ('no-clock',False,True,False,False),
                ('clock-cubic-post',True,False,False,False),
                ('clock-linear-post',True,True,False,False),
                ('clock-linear-pre',True,True,True,False),
                ('clock-linear-pre-image',True,True,True,True)]:
            A=[op.columns(w,clock,linear,pre,image) for w in words]
            rank,a,b,margin=profile(A,exact,y,L,idx,image)
            print(label,rank,round(a,8),round(b,8),margin.round(8),
                  'CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
