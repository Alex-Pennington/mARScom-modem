# SPDX-License-Identifier: GPL-3.0-or-later
"""Keep union of observed finger masks throughout each shadow block."""
from pathlib import Path
import sys
from center603aa import check, change, instrument as base, summarize


def instrument(s):
    s = base(s)
    k = 'const auto& source603=corr;'
    s = change(s,k,k+r'''
            std::array<bool,NF> mask603{};
            if(center603){
                int lo=NF,hi=0,total=0;
                for(const auto& row:used){
                    int count=0;
                    for(int o=0;o<NF;++o){
                        mask603[o]=mask603[o] || row[o];
                        count+=row[o];
                    }
                    lo=std::min(lo,count);
                    hi=std::max(hi,count);
                    total+=count;
                }
                std::fprintf(stderr,"Mask603 %d %d %d %d %d\n",lo,hi,total,
                    int(std::count(mask603.begin(),mask603.end(),true)),int(nsym));
            }
''')
    s = change(s,'center603 ? o!=R :','center603 ? !mask603[o] :')
    return s.replace('center603','union603')


def analyze(seed,log,base,top):
    a,b = [line for line in log if line.startswith('Mask603 ')]
    assert a==b
    lo,hi,total,width,n = map(int,a.split()[1:])
    assert n==40 and 1<=lo<=hi<=width and n*lo<=total<=n*hi
    print('support',seed,lo,hi,total,width,n*width-total)
    rows = [line for line in log if line.startswith('Train603 ')]
    assert len(rows)==4
    if total==n*width:
        assert rows[::2]==rows[1::2]
    for tag,line in zip(('proposal-native','proposal-union','known-native','known-union'),rows):
        print(tag,end=' ')
        summarize(seed,[line],base,top)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]),instrument,analyze)
