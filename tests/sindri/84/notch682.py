"""Exploratory falsification of residual ordering using gain only at joins."""
from pathlib import Path
import sys

import numpy as np
from edge682 import waves, STEP, require, inspect, measure, decode, ratio


def run(stock,tools,out):
    out.mkdir()
    for seed in (6820201,6820202):
        root = out/str(seed)
        root.mkdir()
        dirs = []
        for arm,wav,truth in waves(stock,root,seed):
            if arm not in ('intact','sustained'):
                continue
            start = STEP+36*800
            x = np.frombuffer(wav[44:],dtype='<i2')
            t = np.arange(len(x)-start)
            # Each 400-sample half frame, down to 30% amplitude at its join.
            for width in (0,40,80):
                y = x.copy()
                if width:
                    distance = abs((t+200)%400-200)
                    envelope = 1-.7*np.cos(.5*np.pi*np.minimum(distance/width,1))**2
                    y[start:] = np.rint(x[start:]*envelope).astype('<i2')
                d = root/(arm+str(width))
                d.mkdir()
                path = d/'audio.wav'
                path.write_bytes(wav[:44]+y.tobytes())
                (d/'truth').write_bytes(truth)
                base = decode(tools/'baseline',d,path,'plain')
                obs = decode(tools/'stream',d,path,'observe')
                require(base==obs and base[1]['blocks_same']=='1' and
                        (d/'plain.cat').read_bytes()==(d/'observe.cat').read_bytes(),'observer')
                dirs.append(d)
        require(len(dirs)==6,'inventory')
        for d,(key,off,a,b,signs) in zip(dirs,measure(tools/'replay',dirs),strict=True):
            acq,taps,rx,eq,u,v,ok,seq,n,exact,span = inspect(d)
            require(key==str(d),'identity')
            lines = (d/'observe.log').read_text().splitlines()
            block, = [x for x in lines if x.startswith('  block 0 ')]
            print(seed,d.name,round(ratio(d),5),off,int(taps[15,5].real<0),a,b,ok,seq,n,exact,
                  int(' pass=1 ' in block),max(0,n-300),signs.count('1'),flush=True)


if __name__=='__main__':
    require(sys.byteorder=='little' and __debug__,'platform')
    run(*(Path(x).resolve() for x in sys.argv[1:]))
