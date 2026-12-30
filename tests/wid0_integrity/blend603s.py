# SPDX-License-Identifier: GPL-3.0-or-later
"""Normalized first/refined soft-input reachability. No change to decisions."""
from pathlib import Path
import sys

from truth603q import check
from union603r import instrument as capture


def instrument(s):
    s = capture(s)
    start = s.index('                for(int pass=0;pass<2;pass++){')
    end = s.index('                    std::vector<std::pair<double,uint64_t>> paths;',start)
    s = s[:start]+r'''
                auto scale603=[](const auto& a,const auto& b){
                    double t=0;
                    if(a.size()!=40 || b.size()!=40)std::abort();
                    for(int j=0;j<40;++j)t+=std::abs(a[j])+std::abs(b[j]);
                    if(!(t>0) || !std::isfinite(t))std::abort();
                    return t/80;
                };
                const double u=scale603(s1,s2), v=scale603(rx603a,rx603b);
                std::vector<double> mixA(40),mixB(40);
                for(int j=0;j<40;++j){
                    mixA[j]=s1[j]/u+rx603a[j]/v;
                    mixB[j]=s2[j]/u+rx603b[j]/v;
                }
                for(int pass=0;pass<3;pass++){
                    const auto& x=pass==2?mixA:(pass?rx603a:s1);
                    const auto& y=pass==2?mixB:(pass?rx603b:s2);
''' + s[end:]
    start = s.index('                    std::array<double,40> against{};')
    end = s.index('                }\n\n                for(size_t i=0;i<ranked.size();',start)
    return s[:start]+r'''
                    std::vector<double> closed;
                    int states603[64]={};
                    auto ll603=[&](uint64_t w){
                        double t=0;
                        for(int j=0;j<40;j++){
                            int st=0;
                            for(int n=1;n<=6;n++)st |= ((w>>((j-n+40)%40))&1)<<(n-1);
                            int pair=code.out(st,(w>>j)&1);
                            t+=((pair&1)?-x[j]:x[j])+((pair&2)?-y[j]:y[j]);
                        }
                        return t;
                    };
                    uint64_t idx=0;
                    walsh_visit_paths(x,y,code,[&](const auto& bits){
                        auto w=pack(bits);
                        int st=0;
                        for(int n=1;n<=6;n++)st |= ((w>>(40-n))&1)<<(n-1);
                        if(st!=int(idx++/24))std::abort();
                        ++states603[st];
                        if((w>>34)==(truth>>34))closed.push_back(ll603(w));
                    });
                    for(int n:states603)if(n!=24)std::abort();
                    if(closed.size()!=24 || !std::is_sorted(closed.rbegin(),closed.rend()))std::abort();
                    std::fprintf(stderr,"Blend603 %d %d %d %d %d %a\n",
                        pass,count603,nearest,shortest,int(truth>>34),ll603(truth)-closed.back());
''' + s[end:]


def analyze(seed,log,base,top):
    lines = [l.split() for l in log if l.startswith('Blend603 ')]
    assert len(lines)==3
    for index,(_,p,count,near,short,state,gap) in enumerate(lines):
        assert int(p)==index and int(count)==1536
        if index==0:
            assert (int(near),int(short))==(base,top)
        assert (float.fromhex(gap)>=0)==(int(near)==0) or float.fromhex(gap)==0
        print(seed,index,near,short,state,float.fromhex(gap),int(near)==0 or int(short)<=2)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]),instrument,analyze)
