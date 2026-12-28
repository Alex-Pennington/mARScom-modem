"""Test directional phase contrast on previous and fresh 150L joins."""
from pathlib import Path
import sys

import numpy as np
from timing698 import STEP, START, TURN, FIR, hilbert, require, waves, decode, measure

J = STEP+np.arange(80,572)*400


def contrast(x,delta=0):
    z = hilbert(x[:J[-1]+4096].astype(float),N=524288)
    j = J+delta
    c = np.conj(z[j-6])*z[j+6]*np.exp(-.9j*np.pi)
    u = c.reshape(-1,2)
    p = u.sum(axis=0)/np.abs(u).sum(axis=0)
    return c.real.sum()/np.abs(c).sum(), abs(p[0].imag-p[1].imag)


def score(d):
    lines = (d/'observe.log').read_text().splitlines()
    vote, = [x.split()[3] for x in lines if x.startswith('SIGN646 stream ')]
    h, = [dict(s.split('=',1) for s in x.split()) for x in lines if x.startswith('file=')]
    seq = [x.split()[1] for x in lines if x.startswith('SEQ645 ')][-1]
    require('FALLBACK646' not in lines,'fallback')
    x = np.frombuffer((d/'audio.wav').read_bytes()[44:],dtype='<i2')
    r,q = contrast(x)
    switch = vote=='4/0' and r>=.3711275 and q<.70
    print(d.parent.name,d.name,vote,h['stream_ok'],seq,h['stream_bytes'],
          h['stream_exact'],round(r,7),round(q,7),int(switch),flush=True)


def inventory(roots):
    for root,n in zip(roots,(10,12,18,12,16,16,16,28,16),strict=True):
        ds = sorted(p.parent for p in root.glob('*/*/observe.log'))
        require(len(ds)==n,'coverage')
        for d in ds:
            score(d)


def render(z,arm,winding):
    # At the same sign transitions, compare alternating vs same-sense half turns.
    s = np.zeros(len(z))
    if arm!='intact':
        s[TURN:START] = 1
    if arm=='sustained':
        s[START:] = 1
    if arm in ('data','probe'):
        s[START:] = ((np.arange(len(z)-START)%800)<400)==(arm=='data')
    if winding:
        s = np.cumsum(abs(np.diff(s,prepend=0)))
    phase = np.convolve(np.pad(s,(16,15),mode='edge'),np.ones(32)/32,mode='valid')
    y = (z*np.exp(1j*np.pi*(phase%2))).real
    x = np.rint(.5*np.convolve(y,FIR,mode='same'))
    require(x.min()>=-32768 and x.max()<32768,'overflow')
    return x.astype('<i2')


def run(stock,tools,out):
    out.mkdir()
    for seed in (6990101,6990102):
        root = out/str(seed)
        root.mkdir()
        _,wav,truth = next(waves(stock,root,seed))
        z = hilbert(np.frombuffer(wav[44:],dtype='<i2').astype(float))
        ds = []
        for arm in ('intact','sustained','data','probe'):
            for winding in ((0,1) if arm in ('data','probe') else (0,)):
                d = root/f'{arm}-{winding}'
                d.mkdir()
                path = d/'audio.wav'
                path.write_bytes(wav[:44]+render(z,arm,winding).tobytes())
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
        inventory(paths)
    else:
        require(sys.argv[1]=='fresh','mode')
        run(*paths)
