# SPDX-License-Identifier: GPL-3.0-or-later
"""Select six interior fades by simulated path envelopes only.
The screen has no transmitter, waveform samples, noise or receiver."""
import subprocess
from gate530 import np, sys, capture, test, dest

source = r'''
#include <cstdio>
inline int draw_order=1;
#include "channel/appe_channel.h"
void emit(int seed,int order){
    draw_order=order;
    appe::Rng size(seed,13),a(seed,100),b(seed,101);
    int bytes=12+int(size.uniform()*49);
    int blocks=(8*bytes+71)/40;
    int n=3840+6912+5120*blocks;
    int total=1+long((n-1)*1.000020);
    auto g=appe::fading_gains(total,9600,.5,0,a);
    auto h=appe::fading_gains(total,9600,.5,0,b);
    std::printf("%d %d",seed,bytes);
    for(int j=1920+64;j<n-1920;j+=128){
        int k=std::lround(j*1.000020);
        std::printf(" %.10g %.10g",std::abs(g[k]),std::abs(h[k]));
    }
    std::puts("");
}
int main(){
    emit(5282401,1);
    emit(4710427,0);
    for(int j=5301001;j<=5301128;j++)emit(j,1);
}
'''


def select():
    exe = dest/'fades'
    if not exe.exists():
        subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                        '-Iagree526','-x','c++','-','-o',exe],input=source,text=True,check=True)
    options = {}
    refs = {}
    for line in subprocess.check_output([exe],text=True).splitlines():
        seed,size,*data = line.split()
        seed,size = int(seed),int(size)
        env = np.array(data,float).reshape(-1,2)
        pre = np.sqrt((env[:54]**2).mean(0))
        blocks = env[54:].reshape(-1,40,2)
        rms = np.sqrt((blocks**2).mean((1,2)))
        assert len(rms)==(8*size+71)//40
        if seed in (5282401,4710427):
            for j in ([1,8] if seed==5282401 else [3]):
                refs[seed,j] = blocks[j]
                print('anchor',seed,j,pre,rms,flush=True)
            continue
        if min(pre)<.52 or min(rms[-2:])<.60:
            continue
        for i in range(1,len(blocks)-2):
            if min(np.delete(rms,i))<.47:
                continue
            for key,ref in refs.items():
                distance = min(np.mean((blocks[i]-r)**2)**.5 for r in (ref,ref[:,::-1]))
                options.setdefault(key,[]).append((float(distance),seed,i,float(rms[i])))
    used = set()
    chosen = []
    for key in list(refs)*2:
        row = min(v for v in options[key] if v[1] not in used)
        used.add(row[1])
        chosen.append(row[1])
        print('target',key,row,flush=True)
    return chosen


def cases():
    for j,seed in enumerate(select()):
        yield [seed,-3,75,20,1,0,450,2550,'dual','0'],1,5301201+j,5301301+j


if __name__=='__main__':
    if sys.argv[1:] == ['select']:
        select()
    elif sys.argv[1:] == ['run']:
        for case in cases():
            capture(*case)
            test(case[2])
    else:
        raise ValueError(sys.argv[1:])
