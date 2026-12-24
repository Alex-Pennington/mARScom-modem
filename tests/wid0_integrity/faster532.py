# SPDX-License-Identifier: GPL-3.0-or-later
"""Apply gram531 to both candidate generation scores and local flips during
missing-delay diagnostics. Keep the measured-delay stock computation intact."""
from pathlib import Path
from shutil import copytree,copyfile
from unittest.mock import patch
import numpy as np
from probe532 import dest,change,compile_probe
from cache532 import observe, check531

fast = Path('faster532')


def build():
    fast.mkdir(mode=0o700)
    for d in ('channel','m110d'):
        copytree(dest/d,fast/d)
    copyfile(dest/'bench.cpp',fast/'bench.cpp')
    h = fast/'m110d/appd_walsh.h'
    s = h.read_text()
    start = s.index('    // Precompute the complex inner products')
    end = s.index('        if(size531!=3',start)
    gram = s[start:end]
    s = s[:start]+s[end:]
    # Build once, only for the hypothetical secondary branch. Keep direct
    # evaluation of the final contenders and all prediction waveforms.
    gram = change(gram,'    for(int l=0;l<count;l+=step){',
                  '    if(fitted532)for(int l=0;l<count;l+=step){')
    key = '    std::vector<std::pair<double, uint64_t>> ranked;'
    s = change(s,key,gram+r'''
    auto evaluate532=[&](uint64_t word){
        if(!fitted532)return score(word);
        auto v=fast(word);
        return std::isfinite(v)?v:score(word);
    };
''' + key)
    s = change(s,'const double quality = score(word);','const double quality = evaluate532(word);')
    key = '    auto best = ranked.front();'
    s = change(s,key,r'''
    if(fitted532){
        const double cutoff=ranked.at(shortlist-1).first-1e-10;
        for(auto& p:ranked)if(p.first>=cutoff)p.first=score(p.second);
        std::sort(ranked.rbegin(),ranked.rend());
    }
    std::vector<std::pair<double,uint64_t>> flips532;
    double high532=-1;
    auto best = ranked.front();
    auto consider532=[&](uint64_t w){
        if(!fitted532){
            best=std::max(best,std::make_pair(score(w),w));
            return;
        }
        double value=evaluate532(w);
        if(value>=high532-1e-10)flips532.emplace_back(value,w);
        high532=std::max(value,high532);
    };''')
    # Eliminate an unreachable comparator in this size-three build.
    a = s.index('        if(size531==4){')
    b = s.index('        start=stamp();',a)
    s = s[:a]+s[b:]
    for w in ('one','two'):
        s = change(s,f'best = std::max(best, std::make_pair(score({w}), {w}));',
                   f'consider532({w});')
    key = '    auto predict=[&](uint64_t word,int offset){'
    s = change(s,key,r'''
    for(auto& p:flips532)if(p.first>=high532-1e-10)
        best=std::max(best,std::make_pair(score(p.second),p.second));
''' + key)
    h.write_text(s)
    compile_probe(fast)


def compare(seed):
    g,words,scores,cost = observe(seed)
    with patch.object(check531,'dest',fast):
        new,newwords,newscores,newcost = check531.native(seed,3)
    np.testing.assert_array_equal(g,new)
    assert words==newwords and scores.keys()==newscores.keys()
    for k in scores:
        np.testing.assert_array_equal(scores[k],newscores[k])
    print(seed,'proposals',len(words),'search CPU ms',cost[5],newcost[5],
          'process peak KiB',cost[-1],newcost[-1],flush=True)


if __name__=='__main__':
    if not (fast/'probe').exists():
        build()
    for seed in [5311203,4806902,5270602]:
        compare(seed)
