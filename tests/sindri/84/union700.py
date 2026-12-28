"""Falsify union of raw and filtered absolute phase rules on slower turns."""
from pathlib import Path
import sys

import numpy as np
from direction699 import STEP, TURN, START, J, FIR, hilbert, waves, require, decode, measure


def features(x):
    z = hilbert(x[:J[-1]+4096].astype(float),N=524288)
    c = (np.conj(z[J-6])*z[J+6]*np.exp(-.9j*np.pi)).reshape(-1,2)
    p = c.sum(axis=0)/np.abs(c).sum(axis=0)
    return c.real.sum()/np.abs(c).sum(),sum(abs(p.imag))


def score(d):
    lines = (d/'observe.log').read_text().splitlines()
    vote, = [x.split()[3] for x in lines if x.startswith('SIGN646 stream ')]
    native = (d/'plain.stream.bin').read_bytes()
    truth = (d/'truth').read_bytes()
    require(native==(d/'observe.cat').read_bytes() and 'FALLBACK646' not in lines,'observer')
    h, = [dict(s.split('=',1) for s in x.split()) for x in lines if x.startswith('file=')]
    x = np.frombuffer((d/'audio.wav').read_bytes()[44:],dtype='<i2').astype(float)
    a,b = features(x)
    r,q = features(np.convolve(x[:500000],FIR,mode='same'))
    switch = vote=='4/0' and ((a>=.3711275 and b<.70) or (r>=.3711275 and q<.70))
    print(d.parent.name,d.name,vote,h['stream_ok'],len(native),int(native==truth),
          *(round(v,7) for v in (a,b,r,q)),int(switch),flush=True)


def fresh(stock,tools,out):
    out.mkdir()
    for seed in (7000101,7000102):
        root = out/str(seed)
        root.mkdir()
        _,wav,truth = next(waves(stock,root,seed))
        z = hilbert(np.frombuffer(wav[44:],dtype='<i2').astype(float))
        ds = []
        for arm in ('intact','sustained','data','probe'):
            s = np.zeros(len(z))
            if arm!='intact':
                s[TURN:START] = 1
            if arm in ('data','probe'):
                s[START:] = ((np.arange(len(z)-START)%800)<400)==(arm=='data')
            elif arm=='sustained':
                s[START:] = 1
            for winding in ((0,1) if arm in ('data','probe') else (0,)):
                d = root/f'{arm}-{winding}'
                d.mkdir()
                phase = np.cumsum(abs(np.diff(s,prepend=0))) if winding else s
                phase = np.convolve(np.pad(phase,(32,31),mode='edge'),np.ones(64)/64,mode='valid')
                x = (z*np.exp(1j*np.pi*(phase%2))).real
                y = np.rint(.5*np.convolve(x,FIR,mode='same'))
                require(y.min()>=-32768 and y.max()<32768,'overflow')
                path = d/'audio.wav'
                path.write_bytes(wav[:44]+y.astype('<i2').tobytes())
                (d/'truth').write_bytes(truth)
                native = decode(tools/'baseline',d,path,'plain')
                obs = decode(tools/'stream',d,path,'observe')
                require(native==obs and (d/'plain.cat').read_bytes()==
                        (d/'observe.cat').read_bytes(),'observer')
                ds.append(d)
        for d,(key,off,a,b,_) in zip(ds,measure(tools/'replay',ds),strict=True):
            require(key==str(d),'replay')
            print(a,b,end=' ')
            score(d)


if __name__=='__main__':
    paths = [Path(x).resolve() for x in sys.argv[2:]]
    if sys.argv[1]=='saved':
        for root,count in zip(paths,(10,12,18,12,16,16,16,28,16,12),strict=True):
            ds = sorted(x.parent for x in root.glob('*/*/audio.wav'))
            require(len(ds)==count,'coverage')
            for d in ds:
                score(d)
    else:
        require(sys.argv[1]=='fresh','mode')
        fresh(*paths)
