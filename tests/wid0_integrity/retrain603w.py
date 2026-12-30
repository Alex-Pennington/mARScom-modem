# SPDX-License-Identifier: GPL-3.0-or-later
"""Measure a second training pass with the pre-veto winner. No output override."""
from pathlib import Path
import sys
from truth603q import change, check


def instrument(s):
    begin = s.index('        std::vector<int> interleaved(nbits);')
    end = s.index('        auto refined =',begin)
    body = change(s[begin:end],'s1, s2)) return;', 's1, s2)) std::abort();')
    helper = '''
        auto train603 = [&](const std::vector<int>& v){
            std::vector<double> coded(nbits),s1,s2;
''' + body + '''
            return std::make_pair(s1,s2);
        };
        if(use_predict && ip->input_bits==40 && bq>=0.25 && bq<0.32 && alt_wins){
            auto original603=train603(v);
            if(original603.first!=s1 || original603.second!=s2)std::abort();
        }
'''
    s = s[:end]+helper+s[end:]
    k = 'inline std::vector<int> walsh_recover('
    s = change(s,k,'template<class Trainer>\n'+k)
    s = change(s,'const std::vector<int>& original, int increment) {',
               'const std::vector<int>& original, int increment, Trainer train603) {')
    s = change(s,'s1, s2, code, refined, ip->increment);',
               's1, s2, code, refined, ip->increment, train603);')
    k = '                int all=41, top=41;'
    return change(s,k,k+r'''
                std::vector<int> label603(40);
                for(int j=0;j<40;j++)label603[j]=(best.second>>j)&1;
                auto soft603=train603(label603);
                auto first603=walsh_closed_path(soft603.first,soft603.second,code);
                std::vector<std::pair<double,uint64_t>> visit603;
                walsh_visit_paths(soft603.first,soft603.second,code,[&](const auto& bits){
                    auto w=pack(bits);
                    visit603.emplace_back(score(w),w);
                });
                std::sort(visit603.rbegin(),visit603.rend());
                int minimum603=41,top603=41,rank603=0;
                for(size_t i=0;i<visit603.size();++i){
                    auto w=visit603[i].second;
                    int h=__builtin_popcountll(w^truth);
                    minimum603=std::min(minimum603,h);
                    if(i<shortlist)top603=std::min(top603,h);
                    if(!h)rank603=i+1;
                }
                std::fprintf(stderr,"Train603 %zu %d %d %d %d %d\n",visit603.size(),
                    __builtin_popcountll(pack(first603)^truth),minimum603,top603,rank603,
                    __builtin_popcountll(visit603.front().second^truth));
''')


def analyze(seed,log,base,top):
    record, = [l for l in log if l.startswith('Train603 ')]
    count,first,near,short,rank,winner = map(int,record.split()[1:])
    assert count==1536 and 0<=near<=short<=winner<=40
    assert (rank>0)==(near==0) and (rank==1)==(winner==0)
    print('retrain',seed,first,near,short,rank,winner,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]),instrument,analyze)
