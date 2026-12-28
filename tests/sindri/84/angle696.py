"""Stress the fitted quadrature exception on disjoint noisy joins."""
import sys
from pathlib import Path

import numpy as np
from signed696 import waves, STEP, require, score, decode


def run(stock,tools,out):
    out.mkdir()
    for seed in (6960201,6960202):
        root = out/str(seed)
        root.mkdir()
        start = STEP+36*800
        for arm,wav,truth in waves(stock,root,seed):
            if arm=='restored':
                continue
            x = np.frombuffer(wav[44:],dtype='<i2').astype(float)
            t = np.arange(len(x)-start)
            z = np.random.default_rng(seed+1000).standard_normal(len(t))
            for delay in ([None,0,10] if arm in ('intact','sustained') else [None]):
                d = root/(arm+('Plain' if delay is None else str(delay)))
                d.mkdir()
                y = x.copy()
                if delay is not None:
                    distance = abs((t-delay+200)%400-200)
                    y[start:] *= 1-.92*np.cos(.5*np.pi*np.minimum(distance/24,1))**2
                y[start:] += z*(7000*np.sqrt(8)*10**(-3/20))
                y = np.rint(.32*y)
                require(y.min()>=-32768 and y.max()<32768,'overflow')
                path = d/'audio.wav'
                path.write_bytes(wav[:44]+y.astype('<i2').tobytes())
                (d/'truth').write_bytes(truth)
                base = decode(tools/'baseline',d,path,'plain')
                obs = decode(tools/'stream',d,path,'observe')
                require(base==obs and (d/'plain.cat').read_bytes()==
                        (d/'observe.cat').read_bytes(),'observer')
                fields,xscore,q = score(d)
                print(seed,d.name,*fields,round(xscore,6),round(q,6),
                      int(xscore>.41454791460831636 and q>.01),flush=True)


if __name__=='__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
