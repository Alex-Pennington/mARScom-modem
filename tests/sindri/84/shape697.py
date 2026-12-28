"""Test curvature of the first three known probe residuals against shifted fades."""
from pathlib import Path
import sys

import numpy as np
from split680 import waves, STEP, require, inspect, decode, measure


def shape(d):
    lines = (d/'observe.log').read_text().splitlines()
    frames = [x.split() for x in lines if x.startswith('F679 ')]
    require([int(x[1]) for x in frames]==list(range(286)),'frame coverage')
    data = np.array([list(map(float.fromhex,x[34:52])) for x in frames[40:]]).view(complex)
    _,eq,ref = data.reshape(246,3,3).transpose(2,0,1)
    a,b,c = (eq/ref-1).real.mean(axis=0)
    return 2*b-a-c


def midpoint(roots):
    groups = {0:[],1:[]}
    for root,n in zip(roots,(10,12,18,12,16,16),strict=True):
        ds = sorted(p.parent for p in root.glob('*/*/observe.log'))
        require(len(ds)==n,'inventory')
        for d in ds:
            votes, = [x.split()[3] for x in (d/'observe.log').read_text().splitlines()
                      if x.startswith('SIGN646 stream ')]
            if votes!='4/0':
                continue
            _,_,_,_,_,_,ok,seq,size,exact,_ = inspect(d)
            require(ok==seq==1 and size==(300 if exact else 100),'class')
            groups[exact].append(shape(d))
    require([len(g) for g in groups.values()]==[34,24],'coverage')
    a,b = max(groups[0]),min(groups[1])
    require(a<b,'no separation')
    print('retained',a,b,(a+b)/2,flush=True)
    return (a+b)/2


def test(stock,tools,out,*roots):
    cut = midpoint(roots)
    out.mkdir()
    for seed in (6970101,6970102):
        root = out/str(seed)
        root.mkdir()
        dirs = []
        for arm,wav,truth in waves(stock,root,seed):
            if arm=='restored':
                continue
            start = STEP+36*800
            x = np.frombuffer(wav[44:],dtype='<i2')
            t = np.arange(len(x)-start)
            for delay in (-5,5):
                d = root/f'{arm}{delay:+d}'
                d.mkdir()
                y = x.copy()
                dist = abs((t-delay+200)%400-200)
                gain = 1-.92*np.cos(.5*np.pi*np.minimum(dist/24,1))**2
                y[start:] = np.rint(x[start:]*gain).astype('<i2')
                path = d/'audio.wav'
                path.write_bytes(wav[:44]+y.tobytes())
                (d/'truth').write_bytes(truth)
                base = decode(tools/'baseline',d,path,'plain')
                obs = decode(tools/'stream',d,path,'observe')
                require(base==obs and (d/'plain.cat').read_bytes()==
                        (d/'observe.cat').read_bytes(),'observer')
                dirs.append(d)
        for d,(key,off,a,b,signs) in zip(dirs,measure(tools/'replay',dirs),strict=True):
            require(str(d)==key,'replay order')
            _,_,_,_,_,_,ok,seq,size,exact,_ = inspect(d)
            score = shape(d)
            print(seed,d.name,off,a,b,ok,seq,size,exact,round(score,7),int(score>cut),flush=True)


if __name__=='__main__':
    test(*(Path(x).resolve() for x in sys.argv[1:]))
