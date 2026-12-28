"""Measure 150L phase across each join, against both interiors. Offline only."""
from pathlib import Path
import sys

import numpy as np
from timing698 import render, waves, hilbert, decode, require, measure


def profile(x):
    k = 286520+400*np.arange(492)
    z = hilbert(x[:487016].astype(float),524288)

    def windows(j):
        ix = j[:,None]+np.arange(-40,40)
        c = (z[ix-2].conj()*z[ix+2]*np.exp(-.3j*np.pi)).reshape(246,2,80)
        return c.sum(axis=(0,2))/np.abs(c).sum(axis=(0,2))

    turn,left,right = (windows(k+t) for t in (0,-160,160))
    inside = (left+right)/2
    v = np.r_[turn,left,right]
    return np.r_[np.abs(turn.imag-inside.imag).mean(),(inside.real-turn.real).mean(),v.real,v.imag]


def score(d):
    log = (d/'observe.log').read_text().splitlines()
    vote, = [x.split()[3] for x in log if x.startswith('SIGN646 stream ')]
    truth = (d/'truth').read_bytes()
    msg = (d/'plain.stream.bin').read_bytes()
    good = truth==msg
    require(msg==(d/'observe.cat').read_bytes()==(d/'plain.cat').read_bytes(),'bytes')
    require(len(truth)==300 and len(msg)==(300 if good else 100),'extent')
    require([x.split()[1] for x in log if x.startswith('SEQ645 ')][-1]=='1','sequence')
    require(any(' stream_ok=1 ' in x for x in log) and not any(
            x.startswith('FALLBACK646') for x in log),'native pass')
    blocks = [x for x in log if x.startswith('  block ')]
    require('at=15.040 ' in blocks[0] and all(' pass=1 ' in x for x in blocks),'release')
    x = np.frombuffer((d/'audio.wav').read_bytes()[44:],dtype='<i2')
    v = profile(x)
    print(d.parent.name,d.name,vote,int(good),*v,int(vote=='4/0' and v[0]<.05),flush=True)


def challenge(stock,tools,out):
    out.mkdir()
    for seed in (7010101,7010102):
        root = out/str(seed)
        root.mkdir()
        _,wav,truth = next(waves(stock,root,seed))
        z = hilbert(np.frombuffer(wav[44:],dtype='<i2').astype(float))
        ds = []
        for arm in ('intact','sustained','data','probe'):
            for dip in (0,1):
                d = root/f'{arm}-{dip}'
                d.mkdir()
                path = d/'audio.wav'
                path.write_bytes(wav[:44]+render(z,arm,48,dip).tobytes())
                (d/'truth').write_bytes(truth)
                base = decode(tools/'baseline',d,path,'plain')
                obs = decode(tools/'stream',d,path,'observe')
                require(base==obs,'observer')
                ds.append(d)
        for d,(key,off,a,b,_) in zip(ds,measure(tools/'replay',ds),strict=True):
            require(key==str(d),'order')
            print(a,b,end=' ')
            score(d)


if __name__=='__main__':
    paths = [Path(x).resolve() for x in sys.argv[2:]]
    if sys.argv[1]=='fresh':
        challenge(*paths)
    else:
        require(sys.argv[1]=='saved','command')
        for root,n in zip(paths,(28,16,12,12,10,12,18,12,16,16,16),strict=True):
            files = sorted(root.glob('*/*/audio.wav'))
            require(len(files)==n,'coverage')
            for p in files:
                score(p.parent)
