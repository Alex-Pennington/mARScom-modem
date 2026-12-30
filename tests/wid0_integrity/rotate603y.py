# SPDX-License-Identifier: GPL-3.0-or-later
"""Pair native and raw phase references in shadow training only."""
from pathlib import Path
import sys
from retrain603w import check, change, instrument as original, analyze as summarize


def instrument(s):
    s = original(s)
    k = 'std::vector<std::array<cplx, NF * 4>> corr(nsym);'
    s = change(s,k,k+'\n        auto raw603=corr;')
    k = 'for (size_t k = 0; k < A.size(); ++k) corr[i][k] = A[k] * compensate;'
    s = change(s,k,k+'\n            for(size_t k=0;k<A.size();++k) raw603[i][k]=A[k];')
    start = s.index('auto train603 =')
    end = s.index('return std::make_pair(s1,s2);',start)
    body = change(s[start:end],'const std::vector<int>& v){',
                  'const std::vector<int>& v,bool flat=false){\n'
                  '            const auto& source603=flat?raw603:corr;')
    assert body.count('corr[')==2
    s = s[:start]+body.replace('corr[','source603[')+s[end:]
    k = 'std::vector<int> label603(40);'
    s = change(s,k,'for(int mode603=0;mode603<4;++mode603){\n                '+k)
    s = change(s,'label603[j]=(best.second>>j)&1;',
               'label603[j]=((mode603>=2?truth:best.second)>>j)&1;')
    s = change(s,'train603(label603);','train603(label603,mode603%2);')
    k = '__builtin_popcountll(visit603.front().second^truth));'
    return change(s,k,k+'\n                }')


def analyze(seed,log,base,top):
    rows = [line for line in log if line.startswith('Train603 ')]
    assert len(rows)==4
    for tag,line in zip(('proposal-native','proposal-raw','known-native','known-raw'),rows):
        print(tag,end=' ')
        summarize(seed,[line],base,top)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]),instrument,analyze)
