# SPDX-License-Identifier: GPL-3.0-or-later
"""Scratch integration of the segment cache for the three-word arm.
Retain stock ranking, original tie ordering and exact scoring for close calls."""
from pathlib import Path
from shutil import copytree,copyfile
from unittest.mock import patch
from native531 import change,compile_probe,dest
from gram531 import kernel
import check531
from gate530 import read,grid,candidates,choose,changed,support,np,replay,root,word,unpack,decode

fastdir = Path('fast531')


def build():
    fastdir.mkdir(mode=0o700)
    for d in ['channel','m110d']:
        copytree(dest/d,fastdir/d)
    copyfile(dest/'bench.cpp',fastdir/'bench.cpp')
    h = fastdir/'m110d/appd_walsh.h'
    s = h.read_text()
    encode = s[s.index('        std::array<int, channels * 2>'):s.index('        std::fill(a.begin()')]
    start = s.index('        walsh_visit_paths(ref1',s.index('// Reuse all ranked'))
    end = s.index('        auto now=stamp();',start)
    # Fall back to the stock formula for degenerate windows. Directly
    # re-evaluate the best added word and all contenders within tolerance.
    cache = change(kernel,'if(det<=1e-12)std::abort();','if(det<=1e-12)return score(word);')
    s = s[:start]+cache.replace('ENCODE531',encode)+r'''
        if(size531!=3 || alignments!=3)std::abort();
        std::vector<std::pair<double,uint64_t>> extra;
        double top=-1;
        walsh_visit_paths(ref1,ref2,code,[&](const auto& bits){
            auto w=pack(bits);
            if(seen.insert(w).second){
                double q=fast(w);
                if(!std::isfinite(q))q=score(w);
                top=std::max(q,top);
                extra.emplace_back(q,w);
            }
        });
        auto wide=ranked.front();
        for(auto& p:extra)if(top-p.first<=1e-10)
            wide=std::max(wide,std::make_pair(score(p.second),p.second));
        ranked.front()=wide;
''' +s[end:]
    h.write_text(s)
    compile_probe(fastdir)


def test(seed):
    _,[stock],traces = read(seed)
    with patch.object(check531,'dest',fastdir):
        g,proposals,scores,cost = check531.native(seed,3)
    np.testing.assert_allclose(g[0],support(seed)[1],rtol=0,atol=1e-10)
    edits = {}
    blocks = changed(seed,stock,traces)
    assert sorted(i for i in proposals if 40*(i+1)<=stock[3])==blocks
    for i in blocks:
        old,initial,_,parents = candidates(seed,i,traces)
        parent = int(parents[0])
        pick = choose(grid(seed,'stock',i),old,initial,parent,[])
        assert proposals[i]==[old,initial,parent,parent,pick]
        if pick!=old and min(g[0])>0:
            edits[i] = (old,pick)
    final = replay(seed,stock,edits)
    bits = unpack(stock[-1])
    for i,(old,pick) in edits.items():
        assert word(bits[i*40:i*40+40])==old
        bits[i*40:i*40+40] = decode(pick)
    assert final[:5]==stock[:5] and final[-1]==np.packbits(bits).tobytes().hex()
    print(seed,blocks,sorted(edits),np.round(cost,3).tolist(),flush=True)
    return cost


if __name__=='__main__':
    if not (fastdir/'probe').exists():
        build()
    seeds = [4806902,5291603,5301204,5310205,5270602]
    costs = np.array([test(seed) for seed in seeds])
    print('median extra ms',np.median(costs[:,3:7].sum(1)),'peak KiB',costs[:,-1].max())
