# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen disjoint stress check. Select eight fades from envelopes alone.
Primary = three words, shared preamble spacing. Contrast four words and
training-only spacing. Require at least one exact gain with no new wrong
delivery, exact loss, worsened block, neighbor change or noise delivery.
Do not expand if inactive. No prevalence or release claim."""
import subprocess
import numpy as np
from fades530 import source
from native531 import dest
from order523 import change


def cases():
    exe = dest/'screen'
    if not exe.exists():
        code = source.split('int main(){')[0]
        code = change(code,'void emit(int seed,int order){',
                      'void emit(int seed,int order,double ratio){')
        code = code.replace('1.000020','ratio')
        code += '''
int main(){
    emit(5301117,1,1.000020);
    for(int j=5310001;j<=5310192;j++)emit(j,1,(j%2)?1.000020:0.999980);
}
'''
        subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                        '-Iagree526','-x','c++','-','-o',exe],input=code,text=True,check=True)
    env = {}
    for line in subprocess.check_output([exe],text=True).splitlines():
        seed,size,*data = line.split()
        v = np.array(data,float).reshape(-1,2)
        env[int(seed)] = (v[:54],v[54:].reshape(-1,40,2))
    anchor = env.pop(5301117)[1][2]/np.sqrt(2)
    anchor /= np.sqrt(np.mean(np.sum(anchor**2,axis=1)))
    used = set()
    for j,(delay,power,low,high,target) in enumerate([
            (1,0,450,2550,.46),(1,0,450,2550,.46),
            (1,0,450,2550,.40),(1,0,450,2550,.40),
            (2,0,300,2350,.46),(2,0,300,2700,.46),
            (.5,-6,300,2700,.46),(1,6,450,2550,.46)]):
        sign = (-1)**j
        a = 10**(power/20)
        weights = np.array([1,a])/np.sqrt(1+a*a)
        options = []
        for channel,(preamble,blocks) in env.items():
            if channel in used or channel%2!=int(sign>0):
                continue
            pre = np.sqrt((preamble**2).mean(0))*weights
            if min(pre)<.24 or np.linalg.norm(pre)<.72:
                continue
            x = blocks*weights
            rms = np.sqrt((x*x).sum(2).mean(1))
            if min(rms[-2:])<.60:
                continue
            for k in range(1,len(rms)-2):
                if min(np.delete(rms,k))>.49:
                    dist = min(np.mean((x[k]-target*r)**2) for r in (anchor,anchor[:,::-1]))
                    options.append((float(dist+2*(rms[k]-target)**2),channel,k,float(rms[k])))
        _,ch,k,rms = min(options)
        used.add(ch)
        print('selected',ch,k,round(rms,5),flush=True)
        yield [ch,-3,75*sign,20*sign,delay,power,low,high,'dual','0'],1,5310201+j,5310301+j
    yield [5310193,-3,75,20,1,0,450,2550,'single','0'],1,5310209,5310309
    yield [5310194,-3,-75,-20,1,0,300,2350,'null','0'],1,5310210,5310194


if __name__=='__main__':
    print(list(cases()))
