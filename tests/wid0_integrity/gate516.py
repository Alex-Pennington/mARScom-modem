# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed endpoint, interior blocks 1..8, nonweak first/refined split
and zero detected secondary delay. Compare a two-timing proposal with
a native RAKE training veto. Any exact loss, new wrong, block error
increase or null acceptance rejects. Require a disjoint exact gain."""
from trace515 import execute,capture,load,folder,fixture,subprocess
from native516 import root,read,capture as native_capture
from omit516 import contributions,inputs,shift,offsets,existing,digits,np
from list514 import paths
from train516 import rake
from time import thread_time

# Select by simulated channel magnitude only, before generating audio.
profile=r'''
#include <algorithm>
#include <iostream>
#include <vector>
#include "channel/appe_channel.h"
int main(){
    auto magnitude=[](int seed){
        appe::Rng rng(seed,100);
        auto g=appe::fading_gains(61000,9600,.5,0,rng);
        std::vector<double> y;
        for(int pos=-68;pos<360;pos++)y.push_back(std::abs(g.at(8832+128*pos+64)));
        return y;
    };
    int refs[]={5151006,5151157,5141021};
    int blocks[]={6,6,8};
    for(int group=0;group<3;group++){
        auto ref=magnitude(refs[group]);
        std::vector<std::pair<double,int>> order;
        int start=5161001+160*group;
        for(int seed=start;seed<start+160;seed++){
            auto y=magnitude(seed);
            double target=0,rest=0;
            for(int k=0;k<int(y.size());k++){
                int pos=k-68;
                double err=(y[k]-ref[k])*(y[k]-ref[k]);
                if(pos>=40*blocks[group] && pos<40*(blocks[group]+1+(group==1)))
                    target+=err;
                else rest+=err;
            }
            order.emplace_back(target+.025*rest,seed);
        }
        std::sort(order.begin(),order.end());
        for(int j=0;j<2;j++)std::cout<<order[j].second<<"\n";
    }
}'''

def jobs():
    seeds=[s for s in range(5162001,5163001) if len(fixture(s))==90][:6]
    name=root/'profile'
    name.with_suffix('.cpp').write_text(profile)
    subprocess.run(['g++','-O2','-std=c++17','-Inative516',str(name.with_suffix('.cpp')),
                    '-o',str(name)],check=True)
    fades=list(map(int,subprocess.check_output([name],text=True).split()))
    assert len(set(fades))==len(seeds)==6
    for j,fade in enumerate(fades):
        for mode in ('single','null'):
            yield (seeds[j],fade,5163001+j,-1 if j<2 else 3),mode
    yield (5152182,5151006,5163007,-1),'single'
    yield (5152585,5151157,5163008,3),'single'

def unpack(d):
    # Invert the exact encoded dibits via the existing closed trellis.
    b,u,_=paths(np.eye(4)[d],width=1)
    j=np.flatnonzero((u==d).all(1)).item()
    assert np.array_equal(digits(b[[j]])[0],d)
    return np.packbits(np.roll(b[j],6)).tobytes().hex()

def select(view,adj,native):
    bits,soft,corr,used=native
    first,stock=digits(bits)
    assert np.max(abs(rake(corr,used,first)-soft[1]))<1e-10
    bank=shift(view)
    ks=offsets(view,adj,bank)
    a,b=[existing(view,bank(k))[0] for k in ks[1:]]
    if a!=b:return None,'split'
    d=view.d[a]
    if np.array_equal(d,stock):return None,'stock'
    base,omitted=contributions(corr,used,stock,d)
    if min(base)<=0:return unpack(d),'base veto'
    if omitted[:,1].min()<=0:return unpack(d),'training veto'
    return unpack(d),'accept'

def test(t,mode):
    baseline=execute((*t,1,8),mode)
    (hdr,data,rows),cpu,rss=baseline
    if hdr[2]!='1':
        print(t,mode,'missing',cpu,flush=True)
        return
    if mode=='null' or hdr[:4]!=['1','1','1','360'] or len(data)!=90:
        print(t,mode,'wrong retained',cpu,flush=True)
        return
    eligible=[int(r[0]) for r in rows if 1<=int(r[0])<=8 and float(r[1])>=.25 and int(r[3])]
    decisions={}
    cost=0.
    if eligible:
        key=(*t,min(eligible),max(eligible))
        capture(key,baseline)
        available=[i for i in eligible if list((folder(key)/'grid510/private').glob(f'{i}-*'))]
        if available:native_capture(key)
        for i in available:
            z,adj=load(key,i)
            native=read(key,i)
            stock=digits(native[0])[1]
            assert np.array_equal(stock,z.d[z.ini]) and unpack(stock)==data[10*i:10*i+10]
            begin=thread_time()
            decisions[i]=select(inputs(z),adj,native)
            cost+=thread_time()-begin
    ref=fixture(t[0])
    def errors(x):return (int(ref,16)^int(x,16)).bit_count()
    out=[data]*3
    detail=[]
    for i,(word,label) in decisions.items():
        a=i*10
        if word is None:
            detail.append((i,label))
            continue
        delta=errors(data[:a]+word+data[a+10:])-errors(data)
        detail.append((i,label,delta))
        for j,ok in enumerate([True,label!='base veto',label=='accept']):
            if ok:out[j]=out[j][:a]+word+out[j][a+10:]
    print(t,mode,eligible,detail,list(map(errors,[data,*out])),cpu,round(cost,4),flush=True)

if __name__=='__main__':
    for t,mode in jobs():test(t,mode)
