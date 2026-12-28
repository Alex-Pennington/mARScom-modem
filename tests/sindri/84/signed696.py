"""Challenge signed first-versus-last probe contrast with shorter gain dips."""
from pathlib import Path
import sys

import numpy as np
from split680 import waves, STEP, require, inspect, decode


def score(d):
    *_,ok,seq,n,exact,_ = inspect(d)
    lines = (d/'observe.log').read_text().splitlines()
    frames = [x.split() for x in lines if x.startswith('F679 ')]
    data = np.array([list(map(float.fromhex,x[34:])) for x in frames[40:]]).view(complex)
    rx,eq,ref = data.reshape(246,20,3).transpose(2,0,1)
    z = (eq/ref-1).mean(axis=0)
    offset, = [x.split()[3] for x in lines if x.startswith('SIGN646 stream ')]
    first, = [x for x in lines if x.startswith('  block 0 ')]
    return (offset,ok,seq,n,exact,int(' pass=1 ' in first)),(z[-1]-z[0]).real,-z[0].imag


def learn(roots):
    groups = {0:[],1:[]}
    for root,count in zip(roots,(10,12,18,12),strict=True):
        dirs = sorted(x.parent for x in root.glob('*/*/observe.log'))
        require(len(dirs)==count,'inventory')
        for d in dirs:
            obs,x,y = score(d)
            if obs[0]!='4/0':
                continue
            require(obs[1:3]==(1,1) and obs[-1]==1,'verdict')
            groups[obs[4]].append((x,y))
    require([len(g) for g in groups.values()]==[22,16],'classes')
    for k,g in groups.items():
        print(k,len(g),np.min(g,axis=0),np.max(g,axis=0))
    cut = (max(x for x,y in groups[0])+min(x for x,y in groups[1]))/2
    print('frozen midpoint',cut,flush=True)
    return cut


def run(stock,tools,split,noisy,edge,notch,out):
    cut = learn((split,noisy,edge,notch))
    out.mkdir()
    for seed in (6960101,6960102):
        root = out/str(seed)
        root.mkdir()
        for arm,wav,truth in waves(stock,root,seed):
            if arm=='restored':
                continue
            start = STEP+36*800
            x = np.frombuffer(wav[44:],dtype='<i2')
            t = np.arange(len(x)-start)
            for delay in ([None,0,10] if arm in ('intact','sustained') else [None]):
                d = root/(arm+('Plain' if delay is None else str(delay)))
                d.mkdir()
                y = x.copy()
                if delay is not None:
                    distance = abs((t-delay+200)%400-200)
                    gain = 1-.92*np.cos(.5*np.pi*np.minimum(distance/24,1))**2
                    y[start:] = np.rint(x[start:]*gain).astype('<i2')
                path = d/'audio.wav'
                path.write_bytes(wav[:44]+y.tobytes())
                (d/'truth').write_bytes(truth)
                base = decode(tools/'baseline',d,path,'plain')
                obs = decode(tools/'stream',d,path,'observe')
                require(base==obs and (d/'plain.cat').read_bytes()==
                        (d/'observe.cat').read_bytes(),'observer')
                fields,value,q = score(d)
                print(seed,d.name,*fields,round(value,6),round(q,6),int(value>cut),flush=True)


if __name__=='__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
