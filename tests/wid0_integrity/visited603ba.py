# SPDX-License-Identifier: GPL-3.0-or-later
"""Blind two-score dominance among visited words. No decision override."""
from marker603ak import build,change,trace,Path,sys,TemporaryDirectory,pack,run
from ending603ay import remaining


def observer(s):
    k = '            if(cv<=0){'
    return '#include <set>\n'+change(trace(s),k,r'''
            {
                std::set<uint64_t> pool;
                for(const auto& r:ranked)pool.insert(r.second);
                for(int i=0;i<shortlist;++i){
                    auto w=ranked.at(i).second;
                    for(int a=0;a<channels;++a){
                        auto x=w^(uint64_t{1}<<a);
                        pool.insert(x);
                        for(int b=0;b<a;++b)pool.insert(x^(uint64_t{1}<<b));
                    }
                }
                const double f0=score(initial),p0=predict(initial,0);
                int better=0,both=0;
                double maxgap=-1e30;
                auto win=std::make_pair(f0,initial);
                for(uint64_t w:pool){
                    double f=score(w);
                    win=std::max(win,std::make_pair(f,w));
                    if(f<=f0)continue;
                    ++better;
                    double g=predict(w,0)-p0;
                    if(g>0)++both;
                    maxgap=std::max(maxgap,g);
                }
                if(win!=best)std::abort();
                std::fprintf(stderr,"Visited %ld %llu %llu %zu %d %d %a\n",
                    block,(unsigned long long)initial,(unsigned long long)best.second,
                    pool.size(),better,both,maxgap);
            }
'''+k)


def check(order,r,j,d):
    t,truth,(a,p) = r
    with TemporaryDirectory() as tmp:
        _,(_,ref,(out,)),log = run(t[:-1]+['1'],order,Path(tmp)/'wave',exe=d/'probe')
    assert truth==ref and out==p[:8]+p[-1:]
    pos = [line.split()[2] for line in log if line.startswith('Stage 1 ')][j]
    row, = [line.split()[2:] for line in log if line.startswith('Visited '+pos+' ')]
    initial,best,size,better,both = map(int,row[:5])
    assert initial==pack(p[-1],j) and best==pack(a[-1],j) and initial!=best
    assert 0<=both<=better<size and better>0
    gap = float.fromhex(row[5])
    assert bool(both)==(gap>0)
    print(t[0],j,size,better,both,round(gap,9),flush=True)


def report(root,d):
    targets = {4807938:3,4809573:3,4901320:1,4903740:0}
    build(d,observer)
    for order,r in remaining(root):
        if r[0][0] in targets:
            check(order,r,targets.pop(r[0][0]),d)
    assert not targets


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
