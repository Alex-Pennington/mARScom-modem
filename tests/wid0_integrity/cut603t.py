# SPDX-License-Identifier: GPL-3.0-or-later
"""Measure circular cut effects in the transmitted state, without overriding choices."""
from pathlib import Path
import sys

from truth603q import change, check
from blend603s import instrument as blend, analyze as previous


def instrument(s):
    s = blend(s)
    # Every start has independent metrics. Skip the other 63 for this
    # membership check only. No oracle state is used by the receiver.
    k = 'inline void walsh_visit_paths('
    start = s.rindex('template<class Visit>',0,s.index(k))
    end = s.index('inline thread_local std::vector<double> rx603a',start)
    helper = change(s[start:end],k,'inline void inspect603(int state603, ')
    helper = change(helper,'for (int start = 0; start < states; ++start)',
                    'for (int start=state603;start==state603;++start)')
    s = s[:end]+helper+s[end:]
    key = '                    for(int n:states603)if(n!=24)std::abort();'
    return change(s,key,key+r'''
                    // Select one boundary without looking at the word.
                    double minimum=1e300;
                    int blind=0;
                    for(int cut=0;cut<40;++cut){
                        double weight=0;
                        for(int k=1;k<=6;++k){
                            int j=(cut+40-k)%40;
                            weight+=std::abs(x[j])+std::abs(y[j]);
                        }
                        if(weight<minimum){minimum=weight;blind=cut;}
                    }
                    std::fprintf(stderr,"Cuts603 %d %d",pass,blind);
                    for(int cut=0;cut<40;++cut){
                        auto a=x,b=y;
                        std::rotate(a.begin(),a.begin()+cut,a.end());
                        std::rotate(b.begin(),b.begin()+cut,b.end());
                        int state=0;
                        for(int k=1;k<=6;++k)
                            state|=((truth>>((cut+40-k)%40))&1)<<(k-1);
                        int rank=0,n=0;
                        double prev=1e300;
                        inspect603(state,a,b,code,[&](const auto& bits){
                            uint64_t w=0;
                            double metric=0;
                            for(int j=0;j<40;++j){
                                w|=uint64_t(bits[j])<<((j+cut)%40);
                                int st=0;
                                for(int k=1;k<=6;++k)
                                    st|=bits[(j+40-k)%40]<<(k-1);
                                int pair=code.out(st,bits[j]);
                                metric+=((pair&1)?-a[j]:a[j])+((pair&2)?-b[j]:b[j]);
                            }
                            if(metric>prev || std::abs(metric-ll603(w))>1e-7)std::abort();
                            ++n;
                            if(w==truth)rank=n;
                            prev=metric;
                        });
                        if(n!=24 || (!cut && prev!=closed.back()))std::abort();
                        if(!rank && ll603(truth)>prev+1e-7)std::abort();
                        std::fprintf(stderr," %d",rank);
                    }
                    std::fputc('\n',stderr);
''')


def analyze(seed,log,base,top):
    previous(seed,log,base,top)
    observed = [l.split() for l in log if l.startswith('Cuts603 ')]
    reference = [l.split() for l in log if l.startswith('Blend603 ')]
    assert len(observed)==len(reference)==3
    for i,(_,p,blind,*values) in enumerate(observed):
        ranks = list(map(int,values))
        assert int(p)==i and len(ranks)==40 and all(0<=r<=24 for r in ranks)
        assert bool(ranks[0])==(int(reference[i][3])==0)
        print('cuts',seed,i,'present',sum(r>0 for r in ranks),
              'blind',blind,'rank',ranks[int(blind)],'all',ranks,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]),instrument,analyze)
