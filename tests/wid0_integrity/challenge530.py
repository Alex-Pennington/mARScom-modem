# SPDX-License-Identifier: GPL-3.0-or-later
"""Second disjoint envelope challenge. Choose on fading magnitudes alone."""
import subprocess
import numpy as np
from fades530 import source,dest
from order523 import change


def cases():
    anchors = [(5301117,2,1,0,450,2550,1),
               (4700202,7,2,-6,300,2700,-1),
               (4710175,4,1,6,300,2700,1)]
    exe = dest/'challenge_signed'
    if not exe.exists():
        code = source.split('int main(){')[0]
        code = change(code,'void emit(int seed,int order){',
                      'void emit(int seed,int order,double ratio){')
        code = code.replace('1.000020','ratio')
        code += '''
int main(){
    for(double ratio:{1.000020,0.999980}){
        emit(5301117,1,ratio);
        emit(4700202,0,ratio);
        emit(4710175,0,ratio);
        for(int j=5302001;j<=5302128;j++)emit(j,1,ratio);
    }
}
'''
        subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                        '-Iagree526','-x','c++','-','-o',exe],input=code,text=True,check=True)
    env = {}
    lines = subprocess.check_output([exe],text=True).splitlines()
    assert len(lines)==2*131
    for index,line in enumerate(lines):
        seed,size,*data = line.split()
        v = np.array(data,float).reshape(-1,2)
        env[int(seed),1 if index<131 else -1] = (v[:54],v[54:].reshape(-1,40,2))
    used = set()
    for j,(seed,i,delay,power,low,high,sign) in enumerate(anchors*2):
        a = 10**(power/20)
        weights = np.array([1,a])/np.sqrt(1+a*a)
        ref = env[seed,sign][1][i]*weights
        options = []
        for channel in range(5302001,5302129):
            preamble,blocks = env[channel,sign]
            pre = np.sqrt((preamble**2).mean(0))*weights
            if channel in used or min(pre)<.28 or np.linalg.norm(pre)<.78:
                continue
            x = blocks*weights
            rms = np.sqrt((x*x).sum(2).mean(1))
            if min(rms[-2:])<.62:
                continue
            for k in range(1,len(rms)-2):
                if min(np.delete(rms,k))>.50:
                    options.append((float(np.linalg.norm(x[k]-ref)),channel,k))
        distance,ch,k = min(options)
        used.add(ch)
        print('selection',seed,i,ch,k,round(distance,5),flush=True)
        yield [ch,-3,75*sign,20*sign,delay,power,low,high,'dual','0'],1,5302201+j,5302301+j
    yield [5302129,-3,-75,-20,1,0,450,2550,'single','0'],1,5302207,5302307
    yield [5302130,-3,75,20,1,0,300,2700,'null','0'],1,5302208,5302130


if __name__=='__main__':
    print(list(cases()))
