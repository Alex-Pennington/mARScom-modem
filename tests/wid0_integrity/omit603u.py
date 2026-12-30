# SPDX-License-Identifier: GPL-3.0-or-later
"""Native-cut rank and single-symbol omission. Diagnostic only, no decoder changes."""
from pathlib import Path
import sys

import numpy as np

import state603f as exact
from cut603t import instrument as cut
from truth603q import check


def instrument(s):
    s = cut(s)
    start = s.index('                    // Select one boundary')
    end = s.index('                    std::fprintf(stderr,"Blend603',start)
    return s[:start]+r'''
                    int state=0;
                    for(int i=1;i<=6;i++)state|=((truth>>(40-i))&1)<<(i-1);
                    if(increment!=11)std::abort();
                    std::fprintf(stderr,"Soft603 %d %llu %a",pass,truth,closed.front());
                    for(int i=0;i<40;i++)std::fprintf(stderr," %a %a",x[i],y[i]);
                    std::fputc('\n',stderr);
                    std::fprintf(stderr,"Drop603 %d",pass);
                    for(int omit=-1;omit<40;omit++){
                        auto a=x,b=y;
                        int removed=0;
                        for(int k=0;k<80;k++){
                            if(((k*increment)%80)/2==omit){
                                (k%2?b:a)[k/2]=0;
                                ++removed;
                            }
                        }
                        if(removed!=(omit<0?0:2))std::abort();
                        int rank=0,count=0;
                        inspect603(state,a,b,code,[&](const auto& bits){
                            ++count;
                            if(pack(bits)==truth)rank=count;
                        });
                        if(count!=24)std::abort();
                        std::fprintf(stderr," %d",rank);
                    }
                    std::fputc('\n',stderr);
''' + s[end:]


def rank(soft,word):
    table = exact.metric_table(soft)
    target = exact.score(table,(word<<6)|(word>>34))
    eps = 1e-11*abs(soft).sum()
    above,through,best = exact.state_rank(table,word,target,eps)
    assert through==above+1
    return through,best,eps


def analyze(seed,log,base,top):
    groups = [[x.split()[1:] for x in log if x.startswith(k+' ')]
              for k in ('Soft603','Drop603','Blend603')]
    assert all(len(g)==3 for g in groups)
    for i,(s,d,b) in enumerate(zip(*groups,strict=True)):
        assert s[0]==d[0]==b[0]==str(i)
        if not i:
            assert (int(b[2]),int(b[3]))==(base,top)
        soft = np.array(list(map(float.fromhex,s[3:]))).reshape(40,2)
        r,best,eps = rank(soft,int(s[1]))
        assert abs(best-float.fromhex(s[2]))<=eps
        native,*ranks = map(int,d[1:])
        assert len(ranks)==40 and all(0<=x<=24 for x in ranks)
        assert native==(r if r<=24 else 0)
        assert bool(native)==(int(b[2])==0)
        print('omit',seed,i,r,sum(x>0 for x in ranks),
              [(j,x) for j,x in enumerate(ranks) if x and not native],flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    exact.check()
    check(*map(Path,sys.argv[1:]),instrument,analyze)
