"""I15 stress control. Turn the data or probes independently after frame 36."""
from pathlib import Path
import random
import subprocess
import sys

import numpy as np
from votes646 import decode, require, bits, scan, MARK, STEP
from state679 import TURN, inspect, measure

SEEDS = (6800101,6800102)


def waves(stock, root, seed):
    truth = bytearray(random.Random(seed).randbytes(300))
    truth[100:104] = bytes.fromhex('2d595ab2')
    require(scan(bits(truth)+MARK)==2400 and scan(bits(bytes(x^255 for x in truth)))==800,'marker')
    (root/'payload').write_bytes(truth)
    subprocess.run([stock/'tx','--mode','150L','--lead','0.5','--tail','1.0',
                    root/'payload',root/'src.wav'],capture_output=True,check=True)
    wav = (root/'src.wav').read_bytes()
    x = np.frombuffer(wav[44:],dtype='<i2')
    require(x.min()>-32768 and wav[36:40]==b'data','PCM')
    start = STEP+36*800
    t = np.arange(len(x)-start)
    for name in ('intact','sustained','restored','data','probe'):
        y = x.copy()
        if name!='intact':
            y[TURN:start] *= -1
        # Name the part still inverted in the raw signal.
        if name=='sustained':
            y[start:] *= -1
        elif name in ('data','probe'):
            mask = ((t%800)<400) == (name=='data')
            y[start:][mask] *= -1
        yield name,wav[:44]+y.tobytes(),truth


def run(stock, tools, out):
    out.mkdir()
    for seed in SEEDS:
        root = out/str(seed)
        root.mkdir()
        rows = {}
        for name,wav,truth in waves(stock,root,seed):
            d = root/name
            d.mkdir()
            path = d/'audio.wav'
            path.write_bytes(wav)
            (d/'truth').write_bytes(truth)
            base = decode(tools/'baseline',d,path,'plain')
            obs = decode(tools/'stream',d,path,'observe')
            require(base==obs and base[1]['blocks_same']=='1' and
                    (d/'plain.cat').read_bytes()==(d/'observe.cat').read_bytes(),'observer')
            rows[name] = d
        report(tools,rows)


def report(tools,rows):
    state = None
    for (name,d),(key,off,a,b,signs) in zip(rows.items(),measure(tools/'replay',list(rows.values())),strict=True):
        acq,taps,rx,eq,u,v,ok,marker,n,exact,q = inspect(d)
        require(str(d)==key,'replay order')
        if name=='intact':
            require(ok and exact and off==0,'positive control')
        else:
            require(off==4 and taps[0,5].real>0 and taps[15,5].real<0,'early reversal')
            current = acq,taps[:16].tobytes(),rx[:16].tobytes(),eq[:16].tobytes()
            if state is None:
                state = current
            require(current==state,'different early history')
        logs = (d/'observe.log').read_text().splitlines()
        blocks = [dict(x.split('=',1) for x in l.split()[2:]) for l in logs if l.startswith('  block ')]
        before, = [int(l.split()[1]) for l in logs if l.startswith('FINISH646 ')]
        truth = (d/'truth').read_bytes()
        msg = (d/'observe.stream.bin').read_bytes()
        bad = early = i = 0
        for j,block in enumerate(blocks):
            end = i+int(block['bytes'])
            if int(block['pass']) and msg[i:end]!=truth[i:end]:
                bad += 1
                early += j<before
            i = end
        require(i==n,'extent')
        print(d.parent.name,name,off,a,b,ok,marker,n,exact,round(q,3),signs.count('1'),bad,early,
              max(n-len(truth),0),flush=True)


if __name__=='__main__':
    require(sys.byteorder=='little' and __debug__,'platform')
    run(*(Path(x).resolve() for x in sys.argv[1:]))
