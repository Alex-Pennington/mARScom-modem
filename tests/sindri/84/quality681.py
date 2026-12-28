"""Does first-block quality still separate equalizer turns under noise?"""
from pathlib import Path
import sys

import numpy as np
from split680 import waves, STEP, decode, require, inspect, measure

SEEDS = (6810101,6810102)


def cases(root, stock, seed):
    rng = np.random.default_rng(seed+1000)
    z = None
    start = STEP+36*800
    for name,wav,truth in waves(stock,root,seed):
        if name not in ('intact','sustained'):
            continue
        x = np.frombuffer(wav[44:],dtype='<i2').astype(float)
        if z is None:
            z = rng.standard_normal(len(x)-start)
        for db in (None,3,6):
            y = x.copy()
            if db is not None:
                y[start:] += z * (7000*np.sqrt(8)*10**(-db/20))
            y = np.rint(y*.32)
            require(y.min()>=-32768 and y.max()<32768,'saturation')
            yield name+str(db or 0),wav[:44]+y.astype('<i2').tobytes(),truth


def check(tools, dirs):
    history = {}
    for d,(key,off,a,b,signs) in zip(dirs,measure(tools/'replay',dirs),strict=True):
        require(key==str(d),'order')
        acq,taps,rx,eq,u,v,ok,seq,n,exact,span = inspect(d)
        current = acq,taps[:16].tobytes(),rx[:16].tobytes(),eq[:16].tobytes()
        require(history.setdefault(d.name[:-1],current)==current,'early history')
        lines = (d/'observe.log').read_text().splitlines()
        blocks = [dict(x.split('=',1) for x in l.split()[2:]) for l in lines if l.startswith('  block ')]
        before, = [int(l.split()[1]) for l in lines if l.startswith('FINISH646 ')]
        msg = (d/'observe.cat').read_bytes()
        truth = (d/'truth').read_bytes()
        end = int(blocks[0]['bytes'])
        bad = int(int(blocks[0]['pass']) and msg[:end]!=truth[:end])
        require(end>=86 and len(msg)==n,'extent')
        print(d.parent.name,d.name,off,int(taps[15,5].real<0),a,b,ok,seq,n,exact,
              round(span,3),blocks[0]['q'].split('/')[0],bad,int(bad and before>0),
              max(n-len(truth),0),signs.count('1'),flush=True)


def run(stock,tools,out):
    out.mkdir()
    for seed in SEEDS:
        root = out/str(seed)
        root.mkdir()
        dirs = []
        for name,wav,truth in cases(root,stock,seed):
            d = root/name
            d.mkdir()
            path = d/'audio.wav'
            path.write_bytes(wav)
            (d/'truth').write_bytes(truth)
            base = decode(tools/'baseline',d,path,'plain')
            obs = decode(tools/'stream',d,path,'observe')
            require(base==obs and base[1]['blocks_same']=='1' and
                    (d/'plain.cat').read_bytes()==(d/'observe.cat').read_bytes(),'observer')
            dirs.append(d)
        require(len(dirs)==6,'missing pairs')
        check(tools,dirs)


if __name__=='__main__':
    require(sys.byteorder=='little' and __debug__,'platform')
    run(*(Path(x).resolve() for x in sys.argv[1:]))
