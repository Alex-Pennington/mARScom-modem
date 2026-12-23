# SPDX-License-Identifier: GPL-3.0-or-later
"""Targeted mechanism test only after defer479.build(). Select four fades
from 128 using only simulated gains before decoding. Cross with -1 and +8
dB on the same matched draw, one independent 45-byte payload per fade.
Never screen on receiver results. No count retry, threshold or rule edits."""
from defer479 import Path,fixture,subprocess,test,ThreadPoolExecutor,json

src=r'''
#include <algorithm>
#include <cstdlib>
#include <iostream>
#include <map>
#include "channel/appe_channel.h"
int main(){
    auto profile=[](int seed){
        appe::Rng rng(seed,100);
        auto g=appe::fading_gains(61000,9600,0.5,0,rng);
        std::vector<double> v;
        for(int i=0;i<40;i++){
            int s=8832+6*5120+128*i+64;
            v.push_back(std::abs(g.at(s)));
        }
        return v;
    };
    auto ref=profile(4791001);
    std::vector<std::pair<double,int>> rank;
    for(int f=5100001;f<=5100128;f++){
        auto x=profile(f);
        double e=0;
        for(int i=0;i<40;i++)e+=(x[i]-ref[i])*(x[i]-ref[i]);
        rank.emplace_back(std::sqrt(e/40),f);
    }
    std::sort(rank.begin(),rank.end());
    for(int i=0;i<4;i++)std::cout<<rank[i].second<<" "<<rank[i].first<<"\n";
}'''

if __name__=='__main__':
    Path('profile479.cpp').write_text(src)
    subprocess.run(['g++','-O2','-std=c++17','-Idefer479','profile479.cpp','-o','profile479'],check=True)
    selected=subprocess.check_output(['./profile479'],text=True).splitlines()
    print(json.dumps(selected),flush=True)
    seeds=[s for s in range(5101001,5102001) if len(fixture(s))==90][:4]
    assert len(seeds)==len(selected)==4
    jobs=[(s,int(selected[i].split()[0]),5102001+i,'single',snr)
          for i,s in enumerate(seeds) for snr in (-1,8)]
    with ThreadPoolExecutor(2) as pool:
        for row in pool.map(test,jobs):print(json.dumps(row),flush=True)
