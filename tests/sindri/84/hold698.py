"""Frozen centered phase test. Challenge a slower return without refitting."""
import sys
from pathlib import Path

import numpy as np
from timing698 import waves, hilbert, render, require, decode, measure
from check698 import coherent

CUT = (.336307+.405948)/2


def run(stock,tools,out):
    out.mkdir()
    for seed in (6980201,6980202):
        root = out/str(seed)
        root.mkdir()
        _,wav,truth = next(waves(stock,root,seed))
        analytic = hilbert(np.frombuffer(wav[44:],dtype='<i2').astype(float))
        dirs = []
        for arm in ('intact','sustained','data','probe'):
            for dip in (0,1):
                d = root/f'{arm}-{dip}'
                d.mkdir()
                x = render(analytic,arm,32,dip)
                path = d/'audio.wav'
                path.write_bytes(wav[:44]+x.tobytes())
                (d/'truth').write_bytes(truth)
                base = decode(tools/'baseline',d,path,'plain')
                obs = decode(tools/'stream',d,path,'observe')
                require(base==obs and (d/'plain.cat').read_bytes()==
                        (d/'observe.cat').read_bytes(),'observer')
                dirs.append(d)
        for d,(key,off,a,b,_) in zip(dirs,measure(tools/'replay',dirs),strict=True):
            require(key==str(d),'replay')
            x = np.frombuffer((d/'audio.wav').read_bytes()[44:],dtype='<i2')
            value = list(coherent(x))[5]
            lines = (d/'observe.log').read_text().splitlines()
            require('FALLBACK646' not in lines,'fallback')
            h, = [dict(s.split('=',1) for s in x.split()) for x in lines if x.startswith('file=')]
            seq = [x.split()[1] for x in lines if x.startswith('SEQ645 ')][-1]
            print(seed,d.name,off,a,b,h['stream_ok'],seq,h['stream_bytes'],
                  h['stream_exact'],round(value,7),int(off==4 and value>=CUT),flush=True)


if __name__=='__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
