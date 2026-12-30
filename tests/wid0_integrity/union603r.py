# SPDX-License-Identifier: GPL-3.0-or-later
"""Second-list reachability on four wrong-to-wrong pairs without changing decisions."""
from pathlib import Path
import sys
from truth603q import check, change


def instrument(s):
    k = 'inline std::vector<int> walsh_recover('
    s = change(s,k,'inline thread_local std::vector<double> rx603a,rx603b;\n'+k)
    k = '            // A corrupt first codeword can bias the decision-directed rescore.'
    s = change(s,k,'            rx603a=s1; rx603b=s2;\n'+k)
    k = '                int all=41, top=41;'
    return change(s,k,k+r'''
                for(int pass=0;pass<2;pass++){
                    const auto& x=pass?rx603a:s1;
                    const auto& y=pass?rx603b:s2;
                    std::vector<std::pair<double,uint64_t>> paths;
                    int count603=0;
                    walsh_visit_paths(x,y,code,[&](const auto& bits){
                        uint64_t w=pack(bits);
                        paths.emplace_back(score(w),w);
                        ++count603;
                    });
                    paths.emplace_back(score(initial),initial);
                    std::sort(paths.rbegin(),paths.rend());
                    if(!pass && paths!=ranked)std::abort();
                    int nearest=41,shortest=41;
                    for(size_t i=0;i<paths.size();i++){
                        int h=__builtin_popcountll(paths[i].second^truth);
                        nearest=std::min(nearest,h);
                        if(i<shortlist)shortest=std::min(shortest,h);
                    }
                    std::array<double,40> against{};
                    for(int j=0;j<40;j++){
                        int st=0;
                        for(int n=1;n<=6;n++)st |= ((truth>>((j-n+40)%40))&1)<<(n-1);
                        int pair=code.out(st,(truth>>j)&1);
                        for(int bit=0;bit<2;bit++){
                            double soft=bit?y[j]:x[j];
                            int sym=((2*j+bit)*increment%80)/2;
                            against[sym]+=std::max(0.,((pair>>bit)&1)?soft:-soft);
                        }
                    }
                    std::fprintf(stderr,"Union603 %d %d %d %d",pass,count603,nearest,shortest);
                    for(double v:against)std::fprintf(stderr," %a",v);
                    std::fputc('\n',stderr);
                }
''')


def analyze(seed,log,base,top):
    both = []
    for line in log:
        if not line.startswith('Union603 '):
            continue
        _,p,count,near,short,*v = line.split()
        assert int(p)==len(both) and int(count)==64*24 and len(v)==40
        if p=='0':
            assert (int(near),int(short))==(base,top)
        costs = list(map(float.fromhex,v))
        assert min(costs)>=0 and sum(costs)>0
        ids = sorted(range(40),key=lambda j:-costs[j])[:3]
        print(seed,p,near,short,ids,round(sum(costs[i] for i in ids)/sum(costs),5))
        both.append(int(near)==0 or int(short)<=2)
    assert len(both)==2
    print('reachable',seed,any(both))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root,d = map(Path,sys.argv[1:])
    check(root,d,instrument,analyze)
