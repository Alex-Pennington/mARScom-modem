"""Falsify an edge-power discriminator on fresh paired 150L input."""
from pathlib import Path
import sys

import numpy as np
from split680 import waves, STEP, decode, require, inspect, measure

SEEDS = (6820101,6820102)


def ratio(d):
    lines = (d/'observe.log').read_text().splitlines()
    frames = [x.split() for x in lines if x.startswith('F679 ')]
    require([int(x[1]) for x in frames]==list(range(286)),'frame inventory')
    data = np.array([list(map(float.fromhex,x[34:])) for x in frames[40:]]).view(complex)
    rx,eq,ref = data.reshape(246,20,3).transpose(2,0,1)
    power = np.abs(eq-ref)**2
    edge = power[:,[0,1,2,3,16,17,18,19]].mean()
    middle = power[:,4:16].mean()
    require(edge>0 and middle>0,'empty residual')
    return edge/middle


def learn(tools,split,noisy):
    groups = {0:[],1:[]}
    for root,count in [(tools,56),(split,10),(noisy,12)]:
        ds = sorted(x.parent for x in root.rglob('eq.stream'))
        require(len(ds)==count,'training inventory')
        for d in ds:
            value = ratio(d)
            vote, = [x for x in (d/'observe.log').read_text().splitlines()
                     if x.startswith('SIGN646 stream ')]
            if vote.split()[3]=='4/0':
                groups[int(d.name in ('probe','data'))].append(value)
    for key,values in groups.items():
        print('training',key,len(values),min(values),max(values),flush=True)
    low,high = max(groups[0]),min(groups[1])
    # The geometric midpoint is fixed before any validation capture.
    # If training overlaps, still report its failure and the midpoint.
    return np.sqrt(low*high)


def run(stock,tools,split,noisy,out):
    cutoff = learn(tools,split,noisy)
    print('cutoff',cutoff,flush=True)
    out.mkdir()
    start = STEP+36*800
    for seed in SEEDS:
        root = out/str(seed)
        root.mkdir()
        rng = np.random.default_rng(seed+1000)
        dirs = []
        z = None
        for name,wav,truth in waves(stock,root,seed):
            if name not in ('sustained','data','probe'):
                continue
            x = np.frombuffer(wav[44:],dtype='<i2').astype(float)
            if z is None:
                z = rng.standard_normal(len(x)-start)
            for db in (0,3,6):
                y = x.copy()
                if db:
                    y[start:] += z*(7000*np.sqrt(8)*10**(-db/20))
                y = np.rint(y*.32)
                require(y.min()>=-32768 and y.max()<32768,'overflow')
                d = root/(name+str(db))
                d.mkdir()
                path = d/'audio.wav'
                path.write_bytes(wav[:44]+y.astype('<i2').tobytes())
                (d/'truth').write_bytes(truth)
                base = decode(tools/'baseline',d,path,'plain')
                obs = decode(tools/'stream',d,path,'observe')
                require(base==obs and base[1]['blocks_same']=='1' and
                        (d/'plain.cat').read_bytes()==(d/'observe.cat').read_bytes(),'observer')
                dirs.append(d)
        report(tools,dirs,cutoff)


def report(tools,dirs,cutoff):
    require(len(dirs)==9,'inventory')
    state = None
    for d,(key,off,a,b,signs) in zip(dirs,measure(tools/'replay',dirs),strict=True):
        acq,taps,rx,eq,u,v,ok,seq,n,exact,span = inspect(d)
        require(key==str(d) and off==4 and taps[15,5].real<0,'signature')
        current = acq,taps[:16].tobytes(),rx[:16].tobytes(),eq[:16].tobytes()
        if state is None:
            state = current
        require(current==state,'early mismatch')
        value = ratio(d)
        lines = (d/'observe.log').read_text().splitlines()
        block, = [x for x in lines if x.startswith('  block 0 ')]
        print(d.parent.name,d.name,round(value,5),int(value>cutoff),a,b,ok,seq,n,exact,
              int(' pass=1 ' in block),max(0,n-300),signs.count('1'),flush=True)


if __name__=='__main__':
    require(sys.byteorder=='little' and __debug__,'platform')
    run(*(Path(x).resolve() for x in sys.argv[1:]))
