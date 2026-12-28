"""Shift matched sets of 24 one-symbol phase interruptions on fresh 150L audio."""
from pathlib import Path
import subprocess
import sys
import numpy as np
from split680 import STEP, waves, require, decode


def run(stock,tools,reader,out):
    out.mkdir()
    meta = subprocess.check_output([reader],text=True).splitlines()
    pos = [list(map(int,line.split())) for line in meta[1:3]]
    require(len(set(pos[0]+pos[1]))==48 and all(len(p)==24 for p in pos),'mapping')
    ds = []
    for seed in (7020201,7020202):
        root = out/str(seed)
        root.mkdir()
        for arm,wav,truth in waves(stock,root,seed):
            if arm not in ('intact','sustained','probe'):
                continue
            for name,jj in zip(('clean','startup','shift'),[[],*pos]):
                d = root/f'{arm}-{name}'
                d.mkdir()
                x = np.frombuffer(wav[44:],dtype='<i2').copy()
                for j in jj:
                    t = STEP+20*j
                    x[t-10:t+10] *= -1
                audio = d/'audio.wav'
                audio.write_bytes(wav[:44]+x.tobytes())
                (d/'truth').write_bytes(truth)
                native = decode(tools/'baseline',d,audio,'plain')
                obs = decode(tools/'stream',d,audio,'observe')
                require(native==obs and (d/'plain.cat').read_bytes()==(d/'observe.cat').read_bytes(),'parity')
                ds.append(d)
    subprocess.run([reader,*ds],check=True)


if __name__=='__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
