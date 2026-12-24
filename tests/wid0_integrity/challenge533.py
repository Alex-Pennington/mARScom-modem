# SPDX-License-Identifier: GPL-3.0-or-later
"""Disjoint preamble and parser check. Fixed six duals, two singles and one
null. Select by path magnitudes alone. Stop at nine even if inactive.
Require a fresh exact gain, zero newly wrong or lost deliveries, zero
worsened blocks, untouched neighbors, no null delivery and no single-path
echo accepted. A short 0.5 ms echo lies outside the signed lag search."""
from pathlib import Path
import subprocess
import json
import numpy as np
from fades530 import source
from trace529 import change
from capture530 import capture
from replay533 import trial

WORK = Path('challenge533')


def envelopes():
    WORK.mkdir(mode=0o700, exist_ok=True)
    exe = WORK/'shape'
    if not exe.exists():
        code = change(source.split('int main(){')[0], 'void emit(int seed,int order){',
                      'void emit(int seed,int order,double ratio){').replace('1.000020','ratio')
        code += '''
int main(){
    emit(5321005,1,1.000020);
    for(int j=5330001;j<=5330256;j++)emit(j,1,(j%2)?1.000020:0.999980);
}
'''
        subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                        '-Iagree526','-x','c++','-','-o',exe],input=code,text=True,check=True)
    for line in subprocess.check_output([exe],text=True).splitlines():
        seed,size,*data = line.split()
        v = np.array(data,float).reshape(-1,2)
        blocks = v[54:].reshape(-1,40,2)
        assert len(blocks)==(8*int(size)+71)//40
        yield int(seed),(v[:54],blocks)


def cases():
    shapes = dict(envelopes())
    anchor = shapes.pop(5321005)[1][5]
    target = anchor/np.sqrt(np.mean(np.sum(anchor**2,axis=1)))
    for j,(delay,power,low,high,rms) in enumerate([
            (1,0,450,2550,.42),(1,0,450,2550,.39),
            (1,-6,300,2350,.43),(1,6,300,2700,.40),
            (2,0,450,2550,.40),(.5,0,450,2550,.42)]):
        sign = (-1)**j
        weights = np.array([1.,10**(power/20)])
        weights /= np.linalg.norm(weights)
        options = []
        for seed,(chips,blocks) in shapes.items():
            if seed%2!=int(sign>0):
                continue
            pre = np.sqrt(np.mean(chips**2,0))*weights
            ratio = min(pre)/max(pre)
            if ratio<.2 or ratio>.5 or max(pre)<.68:
                continue
            x = blocks*weights
            levels = np.sqrt((x*x).sum(2).mean(1))
            if min(levels[-2:])<.58:
                continue
            for i in range(1,len(x)-2):
                if min(np.delete(levels,i))<.48:
                    continue
                distance = min(np.mean((x[i]-rms*r)**2) for r in (target,target[:,::-1]))
                options.append((distance+3*(levels[i]-rms)**2,seed,i))
        _,channel,block = min(options)
        shapes.pop(channel)
        print('shape',channel,block,flush=True)
        yield [channel,-3,75*sign,20*sign,delay,power,low,high,'dual','0'],1,5330301+j,5330401+j
    for j,(mode,sign,lo,hi) in enumerate([('single',1,450,2550),('single',-1,300,2350),('null',1,450,2550)]):
        channel=5330261+j
        yield [channel,-3,75*sign,20*sign,1,0,lo,hi,mode,'0'],1,5330307+j,channel if mode=='null' else 5330407+j


if __name__=='__main__':
    for case in list(cases()):
        capture(*case)
        path = WORK/str(case[2])
        if not path.exists():
            result = trial(case[2])
            with path.with_suffix('.partial').open('x') as f:
                json.dump(result,f,allow_nan=False)
            path.with_suffix('.partial').rename(path)
        else:
            print(case[2],json.loads(path.read_text()),flush=True)
