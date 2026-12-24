# SPDX-License-Identifier: GPL-3.0-or-later
"""Bounded falsification of fitted-lag parent selection. Measured lag and
the full votes are comparators. Require a fresh exact gain and zero new
wrongs, exact losses, worsened blocks, changed neighbors or null accepts.
Stop after eight duals, one single and one null regardless of activation."""
import subprocess
import numpy as np
from fades530 import source
from probe532 import dest,change


def envelopes():
    exe = dest/'envelopes'
    if not exe.exists():
        code = source.split('int main(){')[0]
        code = change(code,'void emit(int seed,int order){',
                      'void emit(int seed,int order,double ratio){')
        code = code.replace('1.000020','ratio')
        code += '''
int main(){
    emit(5311045,1,1.000020);
    for(int j=5320001;j<=5320512;j++)emit(j,1,(j%2)?1.000020:0.999980);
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
    env = dict(envelopes())
    pre,blocks = env.pop(5311045)
    target = blocks[3]
    target_ratio = np.linalg.norm(pre[:,0])/np.linalg.norm(pre[:,1])
    used = set()
    # Match path imbalance before the data, then a localized interior fade.
    # Only path magnitudes and channel duration enter the screen.
    for j,(delay,power,low,high) in enumerate([
            (1,0,450,2550),(1,0,450,2550),
            (1,0,450,2550),(1,0,450,2550),
            (1,6,300,2700),(1,-6,300,2350),
            (.5,0,450,2550),(.5,0,450,2550)]):
        sign = (-1)**j
        weights = np.array([1.,10**(power/20)])
        weights /= np.sqrt(np.mean(weights**2))
        options = []
        for seed,(chips,b) in env.items():
            if seed in used or seed%2!=int(sign>0):
                continue
            strength = np.sqrt(np.mean(chips**2,0))*weights
            ratio = min(strength)/max(strength)
            if max(strength)<1.05 or ratio>.46 or ratio<.18:
                continue
            x = (b*weights)[:,:,np.argsort(strength)]
            rms = np.sqrt(np.mean(x*x,(1,2)))
            if min(rms[-2:])<.62:
                continue
            for i in range(1,len(x)-2):
                if min(np.delete(rms,i))<.5:
                    continue
                distance = np.mean((x[i]-target)**2)+2*(rms[i]-.43)**2+(ratio-target_ratio)**2
                options.append((float(distance),seed,i,float(ratio),float(rms[i])))
        _,channel,i,ratio,rms = min(options)
        used.add(channel)
        print('selected',channel,i,round(ratio,5),round(rms,5),flush=True)
        yield [channel,-3,75*sign,20*sign,delay,power,low,high,'dual','0'],1,5320601+j,5320701+j
    yield [5320513,-3,75,20,1,0,450,2550,'single','0'],1,5320609,5320709
    yield [5320514,-3,-75,-20,1,0,300,2350,'null','0'],1,5320610,5320514


if __name__=='__main__':
    print(list(cases()))
